//! P2b: single-owner chronology command actor for invented v7 fixtures ONLY.
//!
//! Compiled exclusively under #[cfg(test)] in lib.rs. Mirrors the bounded
//! single-owner queue/teardown pattern of m32_v7_writer_service without
//! changing PreparedV7Writer, V7WriterAdmission, or the production runtime.
//! Receives ONE caller-created RAM fixture Connection; no path opener, IPC,
//! profile resolution, migration registration, backup, or recovery.

use crate::{
    m32_manual_chronology as chronology,
    m32_p2_fixture_chronology_service::{
        EventChoice, EventPage, FixtureChronologyService, FixtureError, FixtureSnapshot, RelationDraft,
    },
};
use rusqlite::{Connection, TransactionState};
use std::{
    sync::atomic::{AtomicBool, Ordering},
    time::{Duration, Instant},
    sync::{Arc, RwLock, TryLockError},
    sync::mpsc::{self, Receiver, Sender, SyncSender, TrySendError},
    thread,
};

const QUEUE_CAPACITY: usize = 8;
// Fixture-only response budget; VM progress callbacks cooperatively interrupt SQL.
// This is not a hard bound on transaction completion or shutdown.
const RESPONSE_BUDGET: Duration = Duration::from_secs(5);

#[derive(Debug)]
pub(crate) enum ActorError {
    Rejected(FixtureError),
    RejectedAfterClose(FixtureError),
    WorkerRejectedAfterClose(FixtureError),
    StartupUnconfirmed,
    Domain(FixtureError),
    QueueFull,
    SessionBusy,
    StaleSession,
    SessionPoisoned,
    ExpiredBeforeStart,
    OutcomeUnknown,
    Disconnected,
    WorkerPanicked,
    PendingTransactionAtClose,
    TransactionStateUnknownAtClose,
    CloseFailed,
    // The local worker closed successfully, but command results are not settled.
    ClosedWithUnconfirmedOutcome,
    ShutdownUnconfirmed,
}

#[derive(Clone)]
pub(crate) struct AnchorInput {
    pub id: String,
    pub universe_id: String,
    pub time_kind: String,
    pub calendar_id: Option<String>,
    pub event_entity_id: Option<String>,
    pub source_revision_id: Option<String>,
    pub exact_label: Option<String>,
    pub window_start_text: Option<String>,
    pub window_end_text: Option<String>,
    pub precision_text: Option<String>,
}
impl AnchorInput {
    fn draft(&self) -> chronology::AnchorDraft<'_> {
        chronology::AnchorDraft {
            id: &self.id,
            universe_id: &self.universe_id,
            time_kind: &self.time_kind,
            calendar_id: self.calendar_id.as_deref(),
            event_entity_id: self.event_entity_id.as_deref(),
            source_revision_id: self.source_revision_id.as_deref(),
            exact_label: self.exact_label.as_deref(),
            window_start_text: self.window_start_text.as_deref(),
            window_end_text: self.window_end_text.as_deref(),
            precision_text: self.precision_text.as_deref(),
        }
    }
}

#[derive(Clone)]
pub(crate) struct RelationInput {
    pub id: String,
    pub universe_id: String,
    pub before_anchor_id: String,
    pub after_anchor_id: String,
    pub reason: String,
    pub source_revision_id: Option<String>,
}
impl RelationInput {
    fn draft(&self) -> RelationDraft<'_> {
        RelationDraft {
            id: &self.id,
            universe_id: &self.universe_id,
            before_anchor_id: &self.before_anchor_id,
            after_anchor_id: &self.after_anchor_id,
            reason: &self.reason,
            source_revision_id: self.source_revision_id.as_deref(),
        }
    }
}

type Reply<T> = Sender<Result<T, FixtureError>>;
enum Operation {
    Calendar {
        id: String, universe: String, name: String, definition: String,
        reply: Reply<()>,
    },
    Anchor {
        anchor: AnchorInput, relation: Option<RelationInput>, reply: Reply<()>,
    },
    Precedence {
        relation: RelationInput, reply: Reply<()>,
    },
    ListEvents {
        universe: String, after_id: Option<String>, limit: u8, reply: Reply<EventPage>,
    },
    Snapshot {
        universe: String, reply: Reply<FixtureSnapshot>,
    },
    RevokePrecedence {
        decision_id: String, universe: String, prior_id: String,
        reason: String, source_revision_id: Option<String>, reply: Reply<()>,
    },

    // P2d typed test-only restatement; stage-4 SQL overlay required.
    RestatePrecedence {
        id: String, universe: String, prior_id: String,
        before: String, after: String, reason: String,
        source_revision_id: Option<String>, reply: Reply<()>,
    },
    ActiveGraph {
        universe: String, reply: Reply<Vec<chronology::ActivePrecedence>>,
    },

    // P2e: one authored revocation + one restatement; single actor command
    // and a single SQLite IMMEDIATE transaction on the preopened test fixture.
    CorrectPrecedence {
        decision_id: String, restatement_id: String, universe: String,
        prior_id: String, before: String, after: String, reason: String,
        source_revision_id: Option<String>, reply: Reply<()>,
    },

    // P2f: speculative author review, always rolled back on the worker.
    PreviewCorrection {
        decision_id: String, restatement_id: String, universe: String,
        prior_id: String, before: String, after: String, reason: String,
        source_revision_id: Option<String>,
        reply: Reply<crate::m32_p2_fixture_chronology_service::CorrectionPreview>,
    },
}

enum Command {
    Execute(Arc<Admission>, Operation),
    Stop,
}

// Only one side can claim a queued command: the worker to execute it, or
// the caller to withdraw it. Losing a reply after dispatch is ambiguous.
struct Admission {
    deadline: Instant,
    claimed: AtomicBool,
    uncertain: Arc<AtomicBool>,
}

impl Admission {
    fn new(uncertain: Arc<AtomicBool>) -> Self {
        Self {
            deadline: Instant::now() + RESPONSE_BUDGET,
            claimed: AtomicBool::new(false),
            uncertain,
        }
    }

    fn start(&self) -> bool {
        !self.uncertain.load(Ordering::Acquire)
            && Instant::now() < self.deadline
            && !self.claimed.swap(true, Ordering::AcqRel)
            && !self.uncertain.load(Ordering::Acquire)
            && Instant::now() < self.deadline
    }

    fn receive<T>(&self, rx: Receiver<Result<T, FixtureError>>) -> Result<T, ActorError> {
        let remaining = self.deadline.saturating_duration_since(Instant::now());
        match rx.recv_timeout(remaining) {
            // recv_timeout can still return a buffered response at zero.
            Ok(_) if Instant::now() >= self.deadline
                || self.uncertain.load(Ordering::Acquire) => {
                self.uncertain.store(true, Ordering::Release);
                Err(ActorError::OutcomeUnknown)
            }
            Ok(result) => result.map_err(ActorError::Domain),
            Err(error) => {
                if self.claimed.swap(true, Ordering::AcqRel) {
                    self.uncertain.store(true, Ordering::Release);
                    return Err(ActorError::OutcomeUnknown);
                }
                if self.uncertain.load(Ordering::Acquire) {
                    return Err(ActorError::OutcomeUnknown);
                }
                if Instant::now() >= self.deadline || error == mpsc::RecvTimeoutError::Timeout {
                    return Err(ActorError::ExpiredBeforeStart);
                }
                Err(ActorError::Disconnected)
            }
        }
    }
}

#[derive(Clone)]
pub(crate) struct FixtureChronologyClient {
    queue: SyncSender<Command>,
    closing: Arc<AtomicBool>,
    uncertain: Arc<AtomicBool>,
    // Each generation has a distinct allocation. A retired client keeps its
    // own revoked flag, never a counter that can wrap back to a valid value.
    revoked: Arc<RwLock<bool>>,
}
// Only an existing fixture owner can hand out this read view. Its universe
// and generation are captured separately from the untrusted query fields.
struct FixtureEventReader {
    client: FixtureChronologyClient,
    universe: String,
}

#[derive(serde::Serialize, serde::Deserialize)]
#[serde(deny_unknown_fields)]
struct EventPageQuery {
    kind: String,
    universe_id: String,
    // A missing cursor is a malformed envelope. null explicitly starts page one.
    #[serde(deserialize_with = "serde::Deserialize::deserialize")]
    after_id: Option<String>,
    limit: u8,
}

// A read-only message. The bound actor client, never this envelope, owns
// the generation. Compact field order is shared with the TS fixture.
#[derive(serde::Serialize, serde::Deserialize)]
#[serde(deny_unknown_fields)]
struct EventPageRequest {
    request_id: u64,
    query: EventPageQuery,
}

// Carry the exact request with its page, never a generation or session token.
#[derive(serde::Serialize)]
struct EventPageReply {
    // Public correlation number only. Generation checks stay with the owner.
    request_id: u64,
    query: EventPageQuery,
    page: EventPage,
}

impl FixtureEventReader {
    // Exercise Tauri's byte types in the test fixture only. No command, handler
    // or AppHandle. Parsed JSON would already have lost duplicate fields.
    fn read_body(&self, body: &tauri::ipc::InvokeBody) -> Result<tauri::ipc::Response, &'static str> {
        let tauri::ipc::InvokeBody::Raw(bytes) = body else {
            return Err("invalid event request");
        };
        let reply = self.read_json(bytes)?;
        Ok(tauri::ipc::Response::new(reply.into_bytes()))
    }

    // Test-only JSON boundary. Never return raw serde, SQLite or actor details.
    fn read_json(&self, bytes: &[u8]) -> Result<String, &'static str> {
        const INVALID: &str = "invalid event request";
        if bytes.len() > 512 {
            return Err(INVALID);
        }
        let request: EventPageRequest = serde_json::from_slice(bytes).map_err(|_| INVALID)?;
        // Serde can also accept positional structs. Require the exact compact
        // object representation before any message enters the actor queue.
        if serde_json::to_vec(&request).map_err(|_| INVALID)?.as_slice() != bytes {
            return Err(INVALID);
        }
        let reply = self.read(request.request_id, request.query)
            .map_err(|_| "event read refused")?;
        let encoded = serde_json::to_string(&reply).map_err(|_| "invalid event reply")?;
        if encoded.len() > 32_768 {
            return Err("invalid event reply");
        }
        Ok(encoded)
    }

    fn read(&self, request_id: u64, query: EventPageQuery) -> Result<EventPageReply, ActorError> {
        // Match the exact positive integer range of the TypeScript caller.
        if !(1..=9_007_199_254_740_991).contains(&request_id) {
            return Err(ActorError::Domain(FixtureError::Stop("invalid request id")));
        }
        if query.kind != "list_events" || query.universe_id != self.universe
            || !self.universe.starts_with("fiction-") || !EventChoice::valid_id(&self.universe)
            || query.after_id.as_deref().is_some_and(|id| !EventChoice::valid_id(id))
            || !(1..=32).contains(&query.limit)
        {
            return Err(ActorError::Domain(FixtureError::Stop("invalid event query")));
        }
        let page = self.client.list_events(self.universe.clone(), query.after_id.clone(), query.limit)?;
        let limit = usize::from(query.limit);
        if page.events.len() > limit || (page.has_more && page.events.len() != limit) {
            return Err(ActorError::Domain(FixtureError::Stop("invalid event reply")));
        }
        let mut previous = query.after_id.as_deref();
        for event in &page.events {
            if !EventChoice::valid_id(&event.id) || previous.is_some_and(|id| event.id.as_str() <= id)
                || !EventChoice::valid_name(&event.name)
            {
                return Err(ActorError::Domain(FixtureError::Stop("invalid event reply")));
            }
            previous = Some(event.id.as_str());
        }
        Ok(EventPageReply { request_id, query, page })
    }
}

impl FixtureChronologyClient {
    fn call<T>(
        &self, make: impl FnOnce(Reply<T>) -> Operation,
    ) -> Result<T, ActorError> {
        if self.closing.load(Ordering::Acquire) {
            return Err(ActorError::Disconnected);
        }
        // Hold the generation through the response decision. On timeout
        // either the command is withdrawn or renewal is blocked before unlock.
        let revoked = self.revoked.try_read().map_err(|error| match error {
            TryLockError::WouldBlock => ActorError::SessionBusy,
            TryLockError::Poisoned(_) => ActorError::SessionPoisoned,
        })?;
        if *revoked {
            return Err(ActorError::StaleSession);
        }
        if self.uncertain.load(Ordering::Acquire) {
            return Err(ActorError::OutcomeUnknown);
        }
        let admission = Arc::new(Admission::new(self.uncertain.clone()));
        let (tx, rx) = mpsc::channel();
        self.queue.try_send(Command::Execute(admission.clone(), make(tx))).map_err(|error| match error {
            TrySendError::Full(_) => ActorError::QueueFull,
            TrySendError::Disconnected(_) => ActorError::Disconnected,
        })?;
        let result = admission.receive(rx);
        // Publish the client's decision before renewal or shutdown can seal
        // this generation. The worker may already have exited at this point.
        drop(revoked);
        result
    }

    pub(crate) fn create_calendar(
        &self, id: String, universe: String, name: String, definition: String,
    ) -> Result<(), ActorError> {
        self.call(|reply| Operation::Calendar { id, universe, name, definition, reply })
    }
    pub(crate) fn create_anchor(
        &self, anchor: AnchorInput, relation: Option<RelationInput>,
    ) -> Result<(), ActorError> {
        self.call(|reply| Operation::Anchor { anchor, relation, reply })
    }
    pub(crate) fn create_precedence(&self, relation: RelationInput) -> Result<(), ActorError> {
        self.call(|reply| Operation::Precedence { relation, reply })
    }
    fn list_events(
        &self, universe: String, after_id: Option<String>, limit: u8,
    ) -> Result<EventPage, ActorError> {
        self.call(|reply| Operation::ListEvents { universe, after_id, limit, reply })
    }
    pub(crate) fn snapshot(&self, universe: String) -> Result<FixtureSnapshot, ActorError> {
        self.call(|reply| Operation::Snapshot { universe, reply })
    }
    pub(crate) fn revoke_precedence(
        &self, decision_id: String, universe: String, prior_id: String,
        reason: String, source_revision_id: Option<String>,
    ) -> Result<(), ActorError> {
        self.call(|reply| Operation::RevokePrecedence {
            decision_id, universe, prior_id, reason, source_revision_id, reply,
        })
    }

    pub(crate) fn restate_precedence(
        &self, id: String, universe: String, prior_id: String,
        before: String, after: String, reason: String,
        source_revision_id: Option<String>,
    ) -> Result<(), ActorError> {
        self.call(|reply| Operation::RestatePrecedence {
            id, universe, prior_id, before, after, reason, source_revision_id, reply,
        })
    }
    pub(crate) fn p2d_active_graph(
        &self, universe: String,
    ) -> Result<Vec<chronology::ActivePrecedence>, ActorError> {
        self.call(|reply| Operation::ActiveGraph { universe, reply })
    }

    pub(crate) fn correct_precedence_atomically(
        &self, decision_id: String, restatement_id: String, universe: String,
        prior_id: String, before: String, after: String, reason: String,
        source_revision_id: Option<String>,
    ) -> Result<(), ActorError> {
        self.call(|reply| Operation::CorrectPrecedence {
            decision_id, restatement_id, universe, prior_id, before, after,
            reason, source_revision_id, reply,
        })
    }

    pub(crate) fn preview_atomic_correction(
        &self, decision_id: String, restatement_id: String, universe: String,
        prior_id: String, before: String, after: String, reason: String,
        source_revision_id: Option<String>,
    ) -> Result<crate::m32_p2_fixture_chronology_service::CorrectionPreview, ActorError> {
        self.call(|reply| Operation::PreviewCorrection {
            decision_id, restatement_id, universe, prior_id, before, after,
            reason, source_revision_id, reply,
        })
    }


}

fn run(mut connection: Connection, rx: Receiver<Command>, closing: Arc<AtomicBool>,
       ready: mpsc::Sender<()>)
    -> Result<(), ActorError>
{
    // End the service borrow before consuming this very connection. A
    // command-loop error must also go through the explicit close path.
    let result = run_commands(&mut connection, rx, closing, ready);
    finish_worker(connection, result)
}

fn finish_worker(connection: Connection, result: Result<(), ActorError>) -> Result<(), ActorError> {
    close_idle_fixture(connection)?;
    result
}

fn close_idle_fixture(connection: Connection) -> Result<(), ActorError> {
    // SQLite can close successfully by rolling back a pending transaction.
    // Observe both a deferred BEGIN and any active schema transaction.
    // Even a failed state query must not skip the explicit close.
    let autocommit = connection.is_autocommit();
    let state = connection.transaction_state::<&str>(None);
    connection.close().map_err(|_| ActorError::CloseFailed)?;
    match state {
        Ok(TransactionState::None) if autocommit => Ok(()),
        Ok(_) => Err(ActorError::PendingTransactionAtClose),
        Err(_) => Err(ActorError::TransactionStateUnknownAtClose),
    }
}

fn run_commands(connection: &mut Connection, rx: Receiver<Command>, closing: Arc<AtomicBool>,
                ready: mpsc::Sender<()>)
    -> Result<(), ActorError>
{
    // The exclusive fixture was validated BEFORE thread transfer; no reopening.
    // No additional SQLite busy-handler sleep after the queue deadline.
    connection.busy_timeout(Duration::ZERO).map_err(|e| ActorError::Rejected(e.into()))?;
    let mut service = FixtureChronologyService::from_already_opened_disposable_v7(connection)
        .map_err(ActorError::Rejected)?;
    // Only the owning thread can confirm its own setup. No command has
    // been admitted yet. A departed caller leaves through finish_worker.
    ready.send(()).map_err(|_| ActorError::StartupUnconfirmed)?;
    drop(ready);
    while let Ok(work) = rx.recv() {
        // A full queue is itself a wake-up. Discard outstanding work once
        // shutdown wins admission, even when the Stop marker did not fit.
        if closing.load(Ordering::Acquire) {
            break;
        }
        let (admission, command) = match work {
            Command::Execute(admission, command) if admission.start() => (admission, command),
            Command::Execute(_, _) => continue,
            Command::Stop => break,
        };
        // Same absolute deadline as the client. Explicit checks also cover
        // short SQL operations that never reach a VM progress callback.
        let cancelled = |admission: &Admission, closing: &AtomicBool| {
            let expired = Instant::now() >= admission.deadline;
            if expired {
                admission.uncertain.store(true, Ordering::Release);
            }
            expired || closing.load(Ordering::Acquire)
                || admission.uncertain.load(Ordering::Acquire)
        };
        if cancelled(&admission, &closing) {
            continue;
        }
        let stop = {
            let admission = admission.clone();
            let closing = closing.clone();
            move || cancelled(&admission, &closing)
        };
        macro_rules! respond {
            ($reply:expr, $work:expr) => {{
                let result = service.with_progress_budget(stop, $work)
                    .map_err(|error| {
                        admission.uncertain.store(true, Ordering::Release);
                        ActorError::Domain(error)
                    })?;
                // Never publish a success after expiry or revocation; the
                // command may already have committed, so don't claim rollback.
                if !cancelled(&admission, &closing) && $reply.send(result).is_err() {
                    admission.uncertain.store(true, Ordering::Release);
                }
            }};
        }
        match command {
            Operation::Calendar { id, universe, name, definition, reply } => {
                respond!(reply, |s| s.create_calendar(&id, &universe, &name, &definition));
            }
            Operation::Anchor { anchor, relation, reply } => {
                respond!(reply, |s| s.create_anchor_with_optional_relation(
                    anchor.draft(), relation.as_ref().map(RelationInput::draft),
                ));
            }
            Operation::Precedence { relation, reply } => {
                respond!(reply, |s| s.create_precedence(relation.draft()));
            }
            Operation::ListEvents { universe, after_id, limit, reply } => {
                respond!(reply, |s| s.list_events(&universe, after_id.as_deref(), limit));
            }
            Operation::Snapshot { universe, reply } => {
                respond!(reply, |s| s.snapshot(&universe));
            }
            Operation::RevokePrecedence {
                decision_id, universe, prior_id, reason, source_revision_id, reply,
            } => {
                respond!(reply, |s| s.revoke_precedence(
                    &decision_id, &universe, &prior_id, &reason,
                    source_revision_id.as_deref(),
                ));
            }

            Operation::RestatePrecedence {
                id, universe, prior_id, before, after, reason,
                source_revision_id, reply,
            } => {
                respond!(reply, |s| s.restate_revoked_precedence(
                    &id, &universe, &prior_id, &before, &after, &reason,
                    source_revision_id.as_deref(),
                ));
            }
            Operation::ActiveGraph { universe, reply } => {
                respond!(reply, |s| s.p2d_active_graph(&universe));
            }

            Operation::CorrectPrecedence {
                decision_id, restatement_id, universe, prior_id, before,
                after, reason, source_revision_id, reply,
            } => {
                respond!(reply, |s| s.correct_precedence_atomically(
                    &decision_id, &restatement_id, &universe, &prior_id,
                    &before, &after, &reason, source_revision_id.as_deref(),
                ));
            }


            Operation::PreviewCorrection {
                decision_id, restatement_id, universe, prior_id,
                before, after, reason, source_revision_id, reply,
            } => {
                respond!(reply, |s| s.preview_atomic_correction(
                    &decision_id, &restatement_id, &universe, &prior_id,
                    &before, &after, &reason, source_revision_id.as_deref(),
                ));
            }
        }
    }
    Ok(())
}

pub(crate) struct FixtureChronologyActor {
    client: FixtureChronologyClient,
    finished: Option<Receiver<Result<(), ActorError>>>,
}
impl FixtureChronologyActor {
    fn validate_before_start(connection: &mut Connection) -> Result<(), FixtureError> {
        // P2b is RAM-only even in tests: never accept a fixture backed by a
        // pathname. This is intentionally stricter than the P2a disk contract.
        let backing: String = connection.query_row(
            "SELECT file FROM pragma_database_list WHERE name='main'",
            [], |row| row.get(0),
        ).map_err(|_| FixtureError::Stop("cannot verify RAM-only main"))?;
        if !backing.is_empty() {
            return Err(FixtureError::Stop("disk-backed database refused"));
        }
        FixtureChronologyService::from_already_opened_disposable_v7(connection)?;
        Ok(())
    }

    /// Caller-created fixture only. This is not a source-identity gate.
    pub(crate) fn from_preopened_invented_v7(mut connection: Connection)
        -> Result<Self, ActorError>
    {
        // A validation refusal owns the connection but has no worker to
        // finish it. Do not publish a client or imply a session existed.
        if let Err(reason) = Self::validate_before_start(&mut connection) {
            close_idle_fixture(connection)?;
            return Err(ActorError::RejectedAfterClose(reason));
        }
        let (queue, rx) = mpsc::sync_channel(QUEUE_CAPACITY);
        let closing = Arc::new(AtomicBool::new(false));
        let stopping = closing.clone();
        let (done, finished) = mpsc::channel();
        // Keep the connection here until both threads exist. Losing a
        // join handle on a failed supervisor spawn must not orphan SQLite.
        let (handoff, incoming) = mpsc::channel();
        let (ready, startup) = mpsc::channel();
        let Ok(worker) = thread::Builder::new().spawn(move || {
            let db = incoming.recv().map_err(|_| ActorError::StartupUnconfirmed)?;
            run(db, rx, stopping, ready)
        }) else {
            close_idle_fixture(connection)?;
            return Err(ActorError::StartupUnconfirmed);
        };
        let Ok(supervisor) = thread::Builder::new().spawn(move || {
            let _ = done.send(worker.join().unwrap_or(Err(ActorError::WorkerPanicked)));
        }) else {
            drop(handoff);
            close_idle_fixture(connection)?;
            return Err(ActorError::StartupUnconfirmed);
        };
        drop(supervisor);
        if let Err(undelivered) = handoff.send(connection) {
            close_idle_fixture(undelivered.0)?;
            return Err(ActorError::StartupUnconfirmed);
        }
        drop(handoff);
        let start = Instant::now();
        match startup.recv_timeout(RESPONSE_BUDGET) {
            Ok(()) => {}
            Err(mpsc::RecvTimeoutError::Timeout) => {
                closing.store(true, Ordering::Release);
                return Err(ActorError::StartupUnconfirmed);
            }
            Err(mpsc::RecvTimeoutError::Disconnected) => {
                // A missing ready signal alone says nothing about close.
                // Charge the join receipt to the same startup wait budget.
                drop(queue);
                let remaining = RESPONSE_BUDGET.saturating_sub(start.elapsed());
                return Err(match finished.recv_timeout(remaining) {
                    Ok(Err(ActorError::Rejected(reason))) => ActorError::WorkerRejectedAfterClose(reason),
                    Ok(Err(error)) => error,
                    Ok(Ok(())) | Err(_) => ActorError::StartupUnconfirmed,
                });
            }
        }
        Ok(Self {
            client: FixtureChronologyClient {
                queue, closing, revoked: Arc::new(RwLock::new(false)),
                uncertain: Arc::new(AtomicBool::new(false)),
            },
            finished: Some(finished),
        })
    }

    fn event_reader(&self, universe: &str) -> FixtureEventReader {
        FixtureEventReader { client: self.client(), universe: universe.to_owned() }
    }

    pub(crate) fn client(&self) -> FixtureChronologyClient {
        self.client.clone()
    }

    // Only the owner can renew. Preserve the same worker and RAM fixture.
    fn renew_session(&mut self) -> Result<(), ActorError> {
        if self.client.closing.load(Ordering::Acquire) {
            return Err(ActorError::Disconnected);
        }
        let next = Arc::new(RwLock::new(false));
        {
            let mut revoked = self.client.revoked.try_write().map_err(|error| match error {
                TryLockError::WouldBlock => ActorError::SessionBusy,
                TryLockError::Poisoned(_) => ActorError::SessionPoisoned,
            })?;
            if self.client.uncertain.load(Ordering::Acquire) {
                return Err(ActorError::OutcomeUnknown);
            }
            *revoked = true;
        }
        self.client.revoked = next;
        Ok(())
    }

    fn request_stop(&mut self) -> ShutdownReceipt {
        self.client.closing.store(true, Ordering::Release);
        // Every caller takes the receiver exactly once. Drop only requests
        // shutdown when the owner still holds it.
        let finished = self.finished.take().expect("owner holds completion receiver");
        let _ = self.client.queue.try_send(Command::Stop);
        ShutdownReceipt {
            finished,
            revoked: self.client.revoked.clone(),
            uncertain: self.client.uncertain.clone(),
        }
    }

    pub(crate) fn begin_shutdown(mut self) -> ShutdownReceipt {
        self.request_stop()
    }

    pub(crate) fn shutdown(self) -> Result<(), ActorError> {
        match self.begin_shutdown().wait(RESPONSE_BUDGET) {
            ShutdownWait::Finished(result) => result,
            ShutdownWait::Pending(_) => Err(ActorError::ShutdownUnconfirmed),
        }
    }
}

// The receipt keeps the final generation's metadata, never a command sender
// or connection. A timeout returns it so completion stays observable.
pub(crate) struct ShutdownReceipt {
    finished: Receiver<Result<(), ActorError>>,
    revoked: Arc<RwLock<bool>>,
    uncertain: Arc<AtomicBool>,
}

pub(crate) enum ShutdownWait {
    Finished(Result<(), ActorError>),
    Pending(ShutdownReceipt),
}

impl ShutdownReceipt {
    fn seal_after_close(&self) -> Result<(), ActorError> {
        // Joining the worker does not join callers still deciding whether a
        // reply arrived in time. Never block shutdown behind such a caller.
        let mut revoked = self.revoked.try_write()
            .map_err(|_| ActorError::ClosedWithUnconfirmedOutcome)?;
        *revoked = true;
        if self.uncertain.load(Ordering::Acquire) {
            return Err(ActorError::ClosedWithUnconfirmedOutcome);
        }
        Ok(())
    }

    pub(crate) fn wait(self, budget: Duration) -> ShutdownWait {
        match self.finished.recv_timeout(budget) {
            Ok(result) => ShutdownWait::Finished(result.and_then(|()| self.seal_after_close())),
            Err(mpsc::RecvTimeoutError::Disconnected) => ShutdownWait::Finished(Err(ActorError::WorkerPanicked)),
            Err(mpsc::RecvTimeoutError::Timeout) => ShutdownWait::Pending(self),
        }
    }
}

impl Drop for FixtureChronologyActor {
    fn drop(&mut self) {
        if self.finished.is_some() {
            let _ = self.request_stop().wait(RESPONSE_BUDGET);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::database;

    fn invented_v7() -> Connection {
        let mut db = crate::world_time_schema_tests::v6();
        db.execute_batch(
            "INSERT INTO universes(id,name) VALUES ('u1','Invented'),('u2','Other');
             INSERT INTO novels(id,universe_id,series_id,title,sort_order)
               VALUES ('n1','u1',NULL,'Novel',0);
             INSERT INTO chapters(id,novel_id,title,sort_order)
               VALUES ('c1','n1','Chapter',0);
             INSERT INTO scenes(id,chapter_id,title,sort_order)
               VALUES ('s1','c1','Scene',0);
             INSERT INTO scene_text_revisions(id,scene_id,revision_number,content)
               VALUES ('r2','s1',1,'old'),('r3','s1',2,'current');
             INSERT INTO scene_revision_heads(scene_id,revision_id) VALUES ('s1','r3');"
        ).unwrap();
        let tx = db.transaction().unwrap();
        tx.execute_batch(include_str!("../sql/m3_1_world_time_v7_candidate.sql")).unwrap();
        tx.execute_batch(include_str!("../sql/m3_2_chronology_decisions_candidate.sql")).unwrap();
        tx.execute("INSERT INTO schema_migrations(version,name)
                    VALUES (7,'007_create_world_time_foundation')", []).unwrap();
        tx.commit().unwrap();
        assert_eq!(database::current_schema_version(&db).unwrap(), 7);
        db
    }

    fn anchor(id: &str, universe: &str) -> AnchorInput {
        AnchorInput {
            id: id.into(), universe_id: universe.into(), time_kind: "relative".into(),
            calendar_id: None, event_entity_id: None,
            source_revision_id: if universe == "u1" { Some("r2".into()) } else { None },
            exact_label: None, window_start_text: None, window_end_text: None,
            precision_text: None,
        }
    }
    fn before(id: &str, a: &str, b: &str) -> RelationInput {
        RelationInput {
            id: id.into(), universe_id: "u1".into(),
            before_anchor_id: a.into(), after_anchor_id: b.into(),
            reason: "Explicit author order".into(), source_revision_id: Some("r2".into()),
        }
    }

    #[test]
    fn p2b_two_clients_serialize_v7_fixture_without_total_order() {
        let db = invented_v7();
        db.execute_batch(
            "INSERT INTO narrative_entities(id,universe_id,kind,name) VALUES
             ('e1','u1','event','Eclipse'), ('e2','u1','event','Eclipse'),
             ('e0','u2','event','Eclipse'), ('c0','u1','character','Eclipse');"
        ).unwrap();
        let mut owner = FixtureChronologyActor::from_preopened_invented_v7(db).unwrap();
        let first = owner.client();
        let second = owner.client();
        first.create_calendar("cal".into(),"u1".into(),"Cycles".into(),"Fiction".into()).unwrap();
        let page = first.list_events("u1".into(), None, 1).unwrap();
        assert!(page.has_more);
        assert_eq!(page.events.len(), 1);
        assert_eq!(page.events[0].id, "e1");
        let last = second.list_events("u1".into(), Some(page.events[0].id.clone()), 1).unwrap();
        assert!(!last.has_more);
        assert_eq!(last.events.len(), 1);
        assert_eq!(last.events[0].id, "e2");
        assert_eq!(last.events[0].name, page.events[0].name);
        for size in [0, 33] {
            assert!(matches!(first.list_events("u1".into(), None, size),
                             Err(ActorError::Domain(FixtureError::Stop("invalid event page")))));
        }
        let mut linked = anchor("a1", "u1");
        linked.event_entity_id = Some(last.events[0].id.clone());
        let a = thread::spawn(move || first.create_anchor(linked, None));
        let b = thread::spawn(move || second.create_anchor(anchor("a2","u1"), None));
        a.join().unwrap().unwrap();
        b.join().unwrap().unwrap();
        let client=owner.client();
        client.create_precedence(before("edge", "a1", "a2")).unwrap();
        let view=client.snapshot("u1".into()).unwrap();
        assert_eq!(view.current_anchor_ids, vec!["a1","a2"]);
        assert_eq!(view.precedences.len(), 1);
        assert!(view.anchors.iter().all(|a| a.source_revision_id.as_deref()==Some("r2")));
        assert!(client.snapshot("u2".into()).unwrap().anchors.is_empty());
        let linked = view.anchors.iter().find(|a| a.id == "a1").unwrap();
        assert_eq!(linked.event_entity_id.as_deref(), Some("e2"));
        owner.renew_session().unwrap();
        assert!(matches!(client.list_events("u1".into(), None, 1), Err(ActorError::StaleSession)));
        let renewed = owner.client();
        assert_eq!(renewed.list_events("u2".into(), None, 32).unwrap().events[0].id, "e0");
        owner.shutdown().unwrap();
        assert!(matches!(renewed.list_events("u1".into(), None, 1), Err(ActorError::Disconnected)));
    }





    #[test]
    fn p2h_actor_author_impact_does_not_authorize_stale_confirmation() {
        let db = {
            let db = invented_v7();
            db.execute_batch(include_str!("../sql/m3_2_active_precedence_candidate.sql")).unwrap();
            db
        };
        let owner = FixtureChronologyActor::from_preopened_invented_v7(db).unwrap();
        let author = owner.client();
        let other = owner.client();
        for id in ["a1", "a2", "a3"] {
            author.create_anchor(anchor(id, "u1"), None).unwrap();
        }
        author.create_precedence(before("old12", "a1", "a2")).unwrap();
        let preview = author.preview_atomic_correction(
            "decision12".into(), "new21".into(), "u1".into(), "old12".into(),
            "a2".into(), "a1".into(), "Review only".into(), Some("r2".into()),
        ).unwrap();
        let impact = preview.author_impact();
        assert_eq!(impact.removed[0].id, "old12");
        assert_eq!(impact.added[0].id, "new21");
        assert!(impact.unchanged.is_empty());
        other.create_precedence(before("edge13", "a1", "a3")).unwrap();
        other.create_precedence(before("edge32", "a3", "a2")).unwrap();
        assert!(matches!(author.correct_precedence_atomically(
            "decision12".into(), "new21".into(), "u1".into(), "old12".into(),
            "a2".into(), "a1".into(), "Stale candidate".into(), Some("r2".into()),
        ), Err(ActorError::Domain(_))));
        assert_eq!(author.snapshot("u1".into()).unwrap().current_precedence_ids,
                   vec!["edge13", "edge32", "old12"]);
        owner.shutdown().unwrap();
    }

    #[test]
    fn p2g_actor_preview_diff_is_not_committed_and_stale_after_intervening_change() {
        let db = {
            let db = invented_v7();
            db.execute_batch(include_str!("../sql/m3_2_active_precedence_candidate.sql")).unwrap();
            db
        };
        let owner = FixtureChronologyActor::from_preopened_invented_v7(db).unwrap();
        let author = owner.client();
        let parallel = owner.client();
        for id in ["a1","a2","a3"] {
            author.create_anchor(anchor(id, "u1"), None).unwrap();
        }
        author.create_precedence(before("old12","a1","a2")).unwrap();
        let preview=author.preview_atomic_correction(
            "decision12".into(),"new21".into(),"u1".into(),"old12".into(),
            "a2".into(),"a1".into(),"Human review only".into(),Some("r2".into()),
        ).unwrap();
        assert_eq!(preview.active_before.iter().map(|e|e.id.as_str()).collect::<Vec<_>>(),
                   vec!["old12"]);
        assert_eq!(preview.active_after.iter().map(|e|e.id.as_str()).collect::<Vec<_>>(),
                   vec!["new21"]);
        assert_eq!(author.p2d_active_graph("u1".into()).unwrap(),preview.active_before);
        parallel.create_precedence(before("edge13","a1","a3")).unwrap();
        parallel.create_precedence(before("edge32","a3","a2")).unwrap();
        assert!(matches!(author.correct_precedence_atomically(
            "decision12".into(),"new21".into(),"u1".into(),"old12".into(),
            "a2".into(),"a1".into(),"Stale proposal is now cycle".into(),Some("r2".into()),
        ),Err(ActorError::Domain(_))));
        assert_eq!(author.snapshot("u1".into()).unwrap().current_precedence_ids,
                   vec!["edge13","edge32","old12"]);
        assert!(author.p2d_active_graph("u2".into()).unwrap().is_empty());
        owner.shutdown().unwrap();
        assert!(matches!(author.p2d_active_graph("u1".into()),Err(ActorError::Disconnected)));
    }

    #[test]
    fn p2f_actor_preview_is_not_a_confirmation_token_and_detects_intervening_edges() {
        let db = {
            let db = invented_v7();
            db.execute_batch(include_str!("../sql/m3_2_active_precedence_candidate.sql"))
                .expect("Invented v7 RAM only");
            db
        };
        let owner = FixtureChronologyActor::from_preopened_invented_v7(db).unwrap();
        let preview_client = owner.client();
        let other_client = owner.client();
        for id in ["a1","a2","a3"] {
            preview_client.create_anchor(anchor(id,"u1"),None).unwrap();
        }
        preview_client.create_precedence(before("old12","a1","a2")).unwrap();
        let dry_run=preview_client.preview_atomic_correction(
            "decision12".into(),"new21".into(),"u1".into(),"old12".into(),
            "a2".into(),"a1".into(),"Author must confirm separately".into(),Some("r2".into()),
        ).unwrap();
        assert_eq!(dry_run.prior_precedence_id,"old12");
        assert_eq!(dry_run.proposed.id,"new21");
        assert_eq!(preview_client.snapshot("u1".into()).unwrap().current_precedence_ids,
                   vec!["old12"]);
        // A second serialized client changes the candidate graph AFTER preview.
        // The dry-run is not a token authorizing a stale write.
        other_client.create_precedence(before("edge13","a1","a3")).unwrap();
        other_client.create_precedence(before("edge32","a3","a2")).unwrap();
        assert!(matches!(preview_client.correct_precedence_atomically(
            "decision12".into(),"new21".into(),"u1".into(),"old12".into(),
            "a2".into(),"a1".into(),"Would now form an active cycle".into(),Some("r2".into()),
        ), Err(ActorError::Domain(_))));
        assert_eq!(preview_client.snapshot("u1".into()).unwrap().current_precedence_ids,
                   vec!["edge13","edge32","old12"]);
        assert_eq!(preview_client.p2d_active_graph("u1".into()).unwrap().len(),3);
        assert!(preview_client.snapshot("u2".into()).unwrap().anchors.is_empty());
        owner.shutdown().unwrap();
        assert!(matches!(preview_client.snapshot("u1".into()), Err(ActorError::Disconnected)));
    }

    #[test]
    fn p2e_actor_atomic_correction_is_single_command_and_failure_is_non_destructive() {
        let db = {
            let db = invented_v7();
            db.execute_batch(include_str!("../sql/m3_2_active_precedence_candidate.sql"))
                .expect("P2e inventoried overlay in RAM only");
            db
        };
        let owner = FixtureChronologyActor::from_preopened_invented_v7(db).unwrap();
        let client = owner.client();
        client.create_anchor(anchor("a1", "u1"), None).unwrap();
        client.create_anchor(anchor("a2", "u1"), None).unwrap();
        client.create_anchor(anchor("a3", "u1"), None).unwrap();
        client.create_precedence(before("old12", "a1", "a2")).unwrap();
        client.create_precedence(before("edge23", "a2", "a3")).unwrap();
        assert!(matches!(client.correct_precedence_atomically(
            "bad-decision".into(), "bad-cycle".into(), "u1".into(),
            "old12".into(), "a3".into(), "a2".into(),
            "Author tried cyclic rewrite".into(), Some("r2".into()),
        ), Err(ActorError::Domain(_))));
        assert_eq!(client.snapshot("u1".into()).unwrap().current_precedence_ids,
                   vec!["edge23", "old12"]);
        client.correct_precedence_atomically(
            "decision12".into(), "new21".into(), "u1".into(),
            "old12".into(), "a2".into(), "a1".into(),
            "Author revised history ordering".into(), Some("r2".into()),
        ).unwrap();
        let current = client.p2d_active_graph("u1".into()).unwrap();
        assert_eq!(current.len(), 2);
        let reverse = current.iter().find(|edge| edge.id == "new21").unwrap();
        assert_eq!((reverse.before_anchor_id.as_str(), reverse.after_anchor_id.as_str(),
                    reverse.origin.as_str()), ("a2", "a1", "restatement"));
        assert_eq!(client.snapshot("u1".into()).unwrap().precedences.len(), 2);
        assert_eq!(client.snapshot("u1".into()).unwrap().current_precedence_ids,
                   vec!["edge23"]);
        assert!(client.p2d_active_graph("u2".into()).unwrap().is_empty());
        owner.shutdown().unwrap();
        assert!(matches!(client.p2d_active_graph("u1".into()), Err(ActorError::Disconnected)));
    }

    #[test]
    fn p2d_actor_serialized_restatement_preserves_original_and_refuses_duplicates() {
        let db = {
            let db = invented_v7();
            db.execute_batch(include_str!("../sql/m3_2_active_precedence_candidate.sql"))
                .expect("P2d overlay on invented RAM only");
            db
        };
        let owner = FixtureChronologyActor::from_preopened_invented_v7(db).unwrap();
        let client = owner.client();
        client.create_anchor(anchor("a1", "u1"), None).unwrap();
        client.create_anchor(anchor("a2", "u1"), None).unwrap();
        client.create_precedence(before("old12", "a1", "a2")).unwrap();
        client.revoke_precedence(
            "rev12".into(), "u1".into(), "old12".into(),
            "Explicit author retirement".into(), Some("r2".into()),
        ).unwrap();
        client.restate_precedence(
            "correct21".into(), "u1".into(), "old12".into(),
            "a2".into(), "a1".into(), "Explicit author reversal".into(),
            Some("r2".into()),
        ).unwrap();
        let current = client.p2d_active_graph("u1".into()).unwrap();
        assert_eq!(current.len(), 1);
        assert_eq!(current[0].id, "correct21");
        assert_eq!(current[0].origin, "restatement");
        assert_eq!(current[0].before_anchor_id, "a2");
        assert_eq!(current[0].after_anchor_id, "a1");
        assert_eq!(client.snapshot("u1".into()).unwrap().precedences.len(), 1);
        assert!(matches!(client.restate_precedence(
            "duplicate".into(), "u1".into(), "old12".into(),
            "a2".into(), "a1".into(), "Duplicate not admitted".into(), None,
        ), Err(ActorError::Domain(_))));
        assert!(matches!(client.restate_precedence(
            "foreign".into(), "u2".into(), "old12".into(),
            "a2".into(), "a1".into(), "Wrong universe".into(), None,
        ), Err(ActorError::Domain(_))));
        assert!(client.p2d_active_graph("u2".into()).unwrap().is_empty());
        owner.shutdown().unwrap();
    }

    #[test]
    fn p2c_actor_revoke_is_serialized_and_retains_historical_relation() {
        let owner = FixtureChronologyActor::from_preopened_invented_v7(invented_v7()).unwrap();
        let client = owner.client();
        client.create_anchor(anchor("a1","u1"), None).unwrap();
        client.create_anchor(anchor("a2","u1"), None).unwrap();
        client.create_precedence(before("edge12","a1","a2")).unwrap();
        assert_eq!(client.snapshot("u1".into()).unwrap().current_precedence_ids, vec!["edge12"]);
        client.revoke_precedence(
            "decision1".into(),"u1".into(),"edge12".into(),
            "Author changed the chronology".into(),Some("r2".into()),
        ).unwrap();
        let state = client.snapshot("u1".into()).unwrap();
        assert_eq!(state.current_precedence_ids, Vec::<String>::new());
        assert_eq!(state.precedences.len(), 1);
        assert_eq!(state.current_anchor_ids, vec!["a1","a2"]);
        assert!(matches!(client.revoke_precedence(
            "decision2".into(),"u1".into(),"edge12".into(),
            "No duplicate retirements".into(),None,
        ), Err(ActorError::Domain(_))));
        assert!(matches!(client.revoke_precedence(
            "foreign".into(),"u2".into(),"edge12".into(),
            "Foreign universe".into(),None,
        ), Err(ActorError::Domain(_))));
        assert!(client.snapshot("u2".into()).unwrap().precedences.is_empty());
        owner.shutdown().unwrap();
    }

    #[test]
    fn p2b_actor_failed_relation_rolls_back_and_refuses_cycle_and_foreign_world() {
        let owner=FixtureChronologyActor::from_preopened_invented_v7(invented_v7()).unwrap();
        let client=owner.client();
        client.create_anchor(anchor("a1","u1"),None).unwrap();
        client.create_anchor(anchor("a2","u1"),Some(before("edge12","a1","a2"))).unwrap();
        assert!(matches!(
            client.create_anchor(anchor("ghost","u1"),Some(before("bad","missing","ghost"))),
            Err(ActorError::Domain(_))
        ));
        assert!(matches!(
            client.create_precedence(before("reverse","a2","a1")),
            Err(ActorError::Domain(_))
        ));
        assert!(matches!(
            client.create_anchor(anchor("foreign","u2"),Some(before("foreignedge","a1","foreign"))),
            Err(ActorError::Domain(_))
        ));
        let view=client.snapshot("u1".into()).unwrap();
        assert_eq!(view.current_anchor_ids,vec!["a1","a2"]);
        assert_eq!(view.precedences.len(),1);
        assert!(client.snapshot("u2".into()).unwrap().anchors.is_empty());
        owner.shutdown().unwrap();
    }

    #[test]
    fn p2b_actor_rejects_unqualified_v6_and_query_only() {
        use rusqlite::hooks::{AuthContext, Authorization};
        let v6=crate::world_time_schema_tests::v6();
        assert!(matches!(
            FixtureChronologyActor::from_preopened_invented_v7(v6),
            Err(ActorError::RejectedAfterClose(FixtureError::Stop("not an isolated writable v7 fixture")))
        ));
        let db=invented_v7();
        db.pragma_update(None,"query_only",true).unwrap();
        assert!(matches!(
            FixtureChronologyActor::from_preopened_invented_v7(db),
            Err(ActorError::RejectedAfterClose(FixtureError::Stop("query_only connection")))
        ));

        // The caller's preflight succeeds. Deny SQL only after transfer,
        // so returning a client before the second validation fails here.
        let db = invented_v7();
        let caller = thread::current().id();
        let denied = Arc::new(AtomicBool::new(false));
        let observed = denied.clone();
        db.authorizer(Some(move |_: AuthContext<'_>| {
            if thread::current().id() == caller {
                Authorization::Allow
            } else {
                observed.store(true, Ordering::Release);
                Authorization::Deny
            }
        })).unwrap();
        assert!(matches!(
            FixtureChronologyActor::from_preopened_invented_v7(db),
            Err(ActorError::WorkerRejectedAfterClose(_))
        ));
        assert!(denied.load(Ordering::Acquire));
    }

    #[test]
    fn p2b_actor_shutdown_and_drop_revoke_cloned_clients() {
        // An implicit rollback at close must not produce a clean receipt.
        let unfinished = invented_v7();
        unfinished.execute_batch("BEGIN").unwrap();
        assert!(matches!(finish_worker(unfinished, Ok(())),
                         Err(ActorError::PendingTransactionAtClose)));

        // A saturated mailbox and no completion must never imply success.
        // No real worker, SQL operation, sleep or clock race in this branch.
        let (queue, inbox) = mpsc::sync_channel(1);
        let (confirm, finished) = mpsc::channel();
        let stalled = FixtureChronologyActor {
            client: FixtureChronologyClient {
                queue, closing: Arc::new(AtomicBool::new(false)),
                revoked: Arc::new(RwLock::new(false)),
                uncertain: Arc::new(AtomicBool::new(false)),
            },
            finished: Some(finished),
        };
        let blocked = stalled.client();
        assert!(blocked.queue.try_send(Command::Stop).is_ok());
        let receipt = stalled.begin_shutdown();
        let ShutdownWait::Pending(pending) = receipt.wait(Duration::ZERO) else {
            panic!("a saturated queue cannot confirm worker shutdown");
        };
        assert!(matches!(inbox.try_recv(), Ok(Command::Stop)));
        assert!(matches!(blocked.snapshot("u1".into()), Err(ActorError::Disconnected)));
        confirm.send(Ok(())).unwrap();
        assert!(matches!(pending.wait(Duration::ZERO), ShutdownWait::Finished(Ok(()))));
        assert!(matches!(blocked.snapshot("u1".into()), Err(ActorError::Disconnected)));
        let mut owner=FixtureChronologyActor::from_preopened_invented_v7(invented_v7()).unwrap();
        let old = owner.client();
        // Keep the sender alive while forcing expiration, without sleeps.
        let mut queued = Admission::new(old.uncertain.clone());
        let (_pending, rx) = mpsc::channel();
        queued.deadline = Instant::now();
        assert!(matches!(queued.receive::<()>(rx), Err(ActorError::ExpiredBeforeStart)));
        assert!(!queued.start());
        // Contrast a veto at COMMIT with a successful transaction whose
        // reply is processed too late. One worker, one invented RAM database.
        let db = invented_v7();
        let veto = Arc::new(AtomicBool::new(false));
        let armed = veto.clone();
        db.commit_hook(Some(move || armed.swap(false, Ordering::AcqRel))).unwrap();
        let mut session = FixtureChronologyActor::from_preopened_invented_v7(db).unwrap();
        let writer = session.client();
        writer.create_anchor(anchor("a1", "u1"), None).unwrap();
        veto.store(true, Ordering::Release);
        assert!(matches!(
            writer.create_anchor(anchor("a2", "u1"), Some(before("edge12", "a1", "a2"))),
            Err(ActorError::Domain(FixtureError::Sql(rusqlite::Error::SqliteFailure(e, _))))
                if e.extended_code == rusqlite::ffi::SQLITE_CONSTRAINT_COMMITHOOK
        ));
        assert!(!veto.load(Ordering::Acquire));
        let rolled_back = writer.snapshot("u1".into()).unwrap();
        assert_eq!(rolled_back.current_anchor_ids, vec!["a1"]);
        assert!(rolled_back.precedences.is_empty());

        // Split dispatch from receipt in this test only. The next FIFO read
        // sees both writes after the worker's COMMIT and autocommit check.
        let deciding = writer.revoked.read().unwrap();
        let mut buffered = Arc::new(Admission::new(writer.uncertain.clone()));
        let (reply, rx) = mpsc::channel();
        let change = Operation::Anchor {
            anchor: anchor("a3", "u1"),
            relation: Some(before("edge13", "a1", "a3")),
            reply,
        };
        assert!(writer.queue.try_send(Command::Execute(buffered.clone(), change)).is_ok());
        // A separate caller observes the effect without recursively taking
        // the writer's read lock or consuming its pending reply.
        let observer = session.client();
        let committed = thread::spawn(move || observer.snapshot("u1".into()))
            .join().unwrap().unwrap();
        assert_eq!(committed.current_anchor_ids, vec!["a1", "a3"]);
        assert_eq!(committed.current_precedence_ids, vec!["edge13"]);
        assert!(buffered.claimed.load(Ordering::Acquire));
        assert!(!writer.uncertain.load(Ordering::Acquire));
        // Only the client deadline is forced. No sleeps or SQLite interruption.
        Arc::get_mut(&mut buffered).expect("worker released the admission").deadline = Instant::now();
        assert!(matches!(buffered.receive(rx), Err(ActorError::OutcomeUnknown)));
        drop(deciding);
        assert!(matches!(writer.snapshot("u1".into()), Err(ActorError::OutcomeUnknown)));
        assert!(matches!(session.renew_session(), Err(ActorError::OutcomeUnknown)));
        assert!(matches!(session.shutdown(), Err(ActorError::ClosedWithUnconfirmedOutcome)));
        // A timely buffered reply must not publish success once another
        // operation has poisoned the shared session outcome.
        let uncertain = Arc::new(AtomicBool::new(false));
        let buffered = Admission::new(uncertain.clone());
        let (ready, rx) = mpsc::channel();
        assert!(buffered.start());
        ready.send(Ok(())).unwrap();
        uncertain.store(true, Ordering::Release);
        assert!(matches!(buffered.receive::<()>(rx), Err(ActorError::OutcomeUnknown)));
        let clone = old.clone();
        // Exercise the admission race deterministically without sleeps.
        old.call(|reply| {
            assert!(matches!(owner.renew_session(), Err(ActorError::SessionBusy)));
            Operation::Snapshot { universe: "u1".into(), reply }
        }).unwrap();
        old.create_anchor(anchor("a1", "u1"), None).unwrap();
        owner.renew_session().unwrap();
        assert!(matches!(clone.create_anchor(anchor("a2", "u1"), None),
                         Err(ActorError::StaleSession)));
        let client=owner.client();
        assert_eq!(client.snapshot("u1".into()).unwrap().current_anchor_ids, vec!["a1"]);
        client.create_anchor(anchor("a2", "u1"), None).unwrap();
        assert!(matches!(old.snapshot("u1".into()), Err(ActorError::StaleSession)));
        owner.shutdown().unwrap();
        assert!(matches!(client.snapshot("u1".into()),Err(ActorError::Disconnected)));
        let mut next=FixtureChronologyActor::from_preopened_invented_v7(invented_v7()).unwrap();
        let mut running = Admission::new(next.client.uncertain.clone());
        let (late, rx) = mpsc::channel();
        assert!(running.start());
        running.deadline = Instant::now();
        assert!(matches!(running.receive::<()>(rx), Err(ActorError::OutcomeUnknown)));
        assert!(late.send(Ok(())).is_err());
        assert!(matches!(next.client().snapshot("u1".into()), Err(ActorError::OutcomeUnknown)));
        assert!(matches!(next.renew_session(), Err(ActorError::OutcomeUnknown)));
        assert!(matches!(next.shutdown(), Err(ActorError::ClosedWithUnconfirmedOutcome)));
        // Model the interval between a buffered reply and the caller's final
        // decision. The real worker can close, but this reader still exists.
        let next = FixtureChronologyActor::from_preopened_invented_v7(invented_v7()).unwrap();
        let reader = next.client();
        let deciding = reader.revoked.read().unwrap();
        assert!(matches!(next.shutdown(), Err(ActorError::ClosedWithUnconfirmedOutcome)));
        drop(deciding);
        assert!(matches!(reader.snapshot("u1".into()), Err(ActorError::Disconnected)));
        let next=FixtureChronologyActor::from_preopened_invented_v7(invented_v7()).unwrap();
        let another=next.client();
        drop(next);
        assert!(matches!(another.snapshot("u1".into()),Err(ActorError::Disconnected)));
    }
    /// P3b consumes the SAME source-controlled fictional golden JSON as the
    /// TypeScript Vitest test. There is no network, wire transport or IPC.
    #[test]
    fn p3b_shared_golden_rust_actor_preserves_exact_historical_provenance() {
        let spec: serde_json::Value = serde_json::from_str(include_str!(
            "../../fixtures/m32_p3b_typed_chronology_contract_v1.json"
        )).unwrap();
        assert_eq!(spec["contract_version"].as_u64(), Some(1));
        assert_eq!(spec["data_origin"].as_str(), Some("fictional_cross_language_test_only"));
        assert_eq!(spec["fixture_name"].as_str(), Some("invented_isolated_chronology_v1"));
        for key in ["production_ipc_authorized", "operator_data_authorized", "writer_admitted"] {
            assert_eq!(spec[key].as_bool(), Some(false), "{key}");
        }
        let universe = spec["universe_id"].as_str().unwrap();
        let scene = spec["scene_id"].as_str().unwrap();
        let historical = spec["historical_revision_id"].as_str().unwrap();
        let head = spec["current_head_revision_id"].as_str().unwrap();
        assert_eq!(universe, "fiction-one");
        assert_eq!(scene, "fiction-s1");
        assert_eq!(historical, "fiction-r2");
        assert_eq!(head, "fiction-r3");
        assert_ne!(historical, head);

        let db = invented_v7();
        // Same source check as the Win32 WAL reference, on the RAM
        // connection before it is handed to the fictional actor.
        #[cfg(windows)]
        crate::m32_r4_wal_shm_disposable_tests::assert_fixture_sqlite_source(&db);
        db.execute_batch(
            "INSERT INTO universes(id,name) VALUES ('fiction-one','Invented P3b world');
             INSERT INTO novels(id,universe_id,series_id,title,sort_order)
               VALUES ('fiction-n1','fiction-one',NULL,'Invented novel',0);
             INSERT INTO chapters(id,novel_id,title,sort_order)
               VALUES ('fiction-c1','fiction-n1','Invented chapter',0);
             INSERT INTO scenes(id,chapter_id,title,sort_order)
               VALUES ('fiction-s1','fiction-c1','Invented scene',0);
             INSERT INTO scene_text_revisions(id,scene_id,revision_number,content)
               VALUES ('fiction-r2','fiction-s1',1,'Earlier fiction'),
                      ('fiction-r3','fiction-s1',2,'Current fiction');
             INSERT INTO scene_revision_heads(scene_id,revision_id)
               VALUES ('fiction-s1','fiction-r3');
             INSERT INTO narrative_entities(id,universe_id,kind,name) VALUES
               ('fiction-event-b','fiction-one','event','Eclipse'),
               ('fiction-event-a','fiction-one','event','Eclipse');"
        ).unwrap();
        // Keep the shared wire examples unchanged. Exercise the service
        // boundary itself, before the outer reader can mask a bad page.
        db.execute("INSERT INTO universes(id,name) VALUES ('fiction-bounds','Bounds')", []).unwrap();
        let edge_name = format!("{}🚂", "界".repeat(158));
        db.execute(
            "INSERT INTO narrative_entities(id,universe_id,kind,name) VALUES
             ('a','fiction-bounds','event',?1), ('b','fiction-bounds','event',?2),
             ('c','fiction-bounds','event',?3), (?4,'fiction-bounds','event','Eclipse')",
            rusqlite::params![&edge_name, format!("{}🚂", "x".repeat(159)),
                "界".repeat(161), "z".repeat(161)],
        ).unwrap();
        let mut owner = FixtureChronologyActor::from_preopened_invented_v7(db).unwrap();
        let bounded = owner.client();
        let page = bounded.list_events("fiction-bounds".into(), None, 1).unwrap();
        assert!(page.has_more);
        assert_eq!(page.events[0].name, edge_name);
        // The extra row only indicates continuation. Once requested, a
        // malformed row rejects the entire page, including any valid prefix.
        for after in [None, Some("b"), Some("c")] {
            assert!(matches!(
                bounded.list_events("fiction-bounds".into(), after.map(str::to_owned), 2),
                Err(ActorError::Domain(FixtureError::Stop("invalid event row")))
            ));
        }
        drop(bounded);
        let reader = owner.event_reader(universe);
        let pages = &spec["event_pages"];
        let decode = |key: &str| serde_json::from_value::<EventPageQuery>(pages[key].clone()).unwrap();
        for invalid_id in [0_u64, 9_007_199_254_740_992] {
            assert!(matches!(reader.read(invalid_id, decode("first")),
                Err(ActorError::Domain(FixtureError::Stop("invalid request id")))));
        }
        use tauri::ipc::{InvokeBody, InvokeResponseBody, IpcResponse};
        let wire = &spec["event_json"];
        let request = |key: &str| wire[key]["request"].as_str().unwrap().as_bytes();
        for key in ["first", "next"] {
            let encoded = reader.read_json(request(key)).unwrap();
            assert_eq!(encoded, wire[key]["reply"].as_str().unwrap());
            let raw = InvokeBody::Raw(request(key).to_vec());
            let response = reader.read_body(&raw).unwrap().body().unwrap();
            let InvokeResponseBody::Raw(bytes) = response else {
                panic!("expected a raw event page");
            };
            assert_eq!(bytes.as_slice(), encoded.as_bytes());
        }
        let parsed = InvokeBody::Json(serde_json::from_slice(request("first")).unwrap());
        for body in [parsed, InvokeBody::Raw(vec![0xff]), InvokeBody::Raw(vec![b' '; 513])] {
            assert!(matches!(reader.read_body(&body), Err("invalid event request")));
        }
        assert_eq!(reader.read_json(&[b' '; 513]), Err("invalid event request"));
        let first_request = wire["first"]["request"].as_str().unwrap();
        for prefix in [r#"{"request_id":0,"#, r#"{"INVENTED_TEXT":true,"#] {
            let invalid = format!("{}{}", prefix, &first_request[1..]);
            assert_eq!(reader.read_json(invalid.as_bytes()), Err("invalid event request"));
        }
        let first = reader.read(1, decode("first")).unwrap();
        let replies = &spec["event_replies"];
        assert_eq!(serde_json::to_value(&first).unwrap(), replies["first"]);
        assert!(first.page.has_more);
        assert_eq!(first.page.events.len(), 1);
        assert_eq!(first.page.events[0].id, "fiction-event-a");
        let next = reader.read(2, decode("next")).unwrap();
        assert_eq!(serde_json::to_value(&next).unwrap(), replies["next"]);
        assert!(!next.page.has_more);
        assert_eq!(next.page.events.len(), 1);
        assert_eq!(next.page.events[0].id, "fiction-event-b");
        let refused = pages["refused"].as_array().unwrap();
        assert_eq!(refused.len(), 11);
        for value in refused {
            // Reject either at decoding or at the bound reader, before enqueue.
            if let Ok(query) = serde_json::from_value::<EventPageQuery>(value.clone()) {
                assert!(matches!(reader.read(3, query),
                    Err(ActorError::Domain(FixtureError::Stop("invalid event query")))));
            }
        }
        owner.renew_session().unwrap();
        assert!(matches!(reader.read(4, decode("first")), Err(ActorError::StaleSession)));
        assert_eq!(reader.read_json(request("first")), Err("event read refused"));
        let stale = InvokeBody::Raw(request("first").to_vec());
        assert!(matches!(reader.read_body(&stale), Err("event read refused")));
        let client = owner.client();
        let commands = spec["anchor_commands"].as_array().unwrap();
        assert_eq!(commands.len(), 3);
        for cmd in commands {
            assert_eq!(cmd["kind"].as_str(), Some("create_anchor_with_optional_relation"));
            assert_eq!(cmd["time_kind"].as_str(), Some("relative"));
            let anchor_id = cmd["anchor_id"].as_str().unwrap();
            let source = cmd["source_revision_id"].as_str().unwrap();
            assert_eq!(source, historical);
            let input = AnchorInput {
                id: anchor_id.to_owned(), universe_id: universe.to_owned(),
                time_kind: "relative".into(),
                calendar_id: None, event_entity_id: None,
                source_revision_id: Some(source.to_owned()),
                exact_label: None, window_start_text: None, window_end_text: None,
                precision_text: None,
            };
            let relation = cmd["relation"].as_object().map(|edge| {
                let after = edge["after_anchor_id"].as_str().unwrap();
                assert_eq!(after, "$new");
                RelationInput {
                    id: edge["id"].as_str().unwrap().into(),
                    universe_id: universe.into(),
                    before_anchor_id: edge["before_anchor_id"].as_str().unwrap().into(),
                    after_anchor_id: anchor_id.into(),
                    reason: edge["reason"].as_str().unwrap().into(),
                    source_revision_id: Some(source.into()),
                }
            });
            client.create_anchor(input, relation).unwrap();
        }
        let actual = client.snapshot(universe.into()).unwrap();
        let expected_ids: Vec<String> = spec["expected_current_anchor_ids"]
            .as_array().unwrap().iter().map(|v| v.as_str().unwrap().to_owned()).collect();
        assert_eq!(actual.current_anchor_ids, expected_ids);
        assert!(actual.anchors.iter().all(|a| a.source_revision_id.as_deref() == Some(historical)));
        let expected_edges = spec["expected_precedences"].as_array().unwrap();
        assert_eq!(actual.precedences.len(), expected_edges.len());
        let edge = &actual.precedences[0];
        assert_eq!(edge.id, expected_edges[0]["id"].as_str().unwrap());
        assert_eq!(edge.before_anchor_id, expected_edges[0]["before_anchor_id"].as_str().unwrap());
        assert_eq!(edge.after_anchor_id, expected_edges[0]["after_anchor_id"].as_str().unwrap());
        let incomparable = spec["expected_incomparable_anchor_id"].as_str().unwrap();
        assert!(!actual.precedences.iter().any(|e|
            e.before_anchor_id == incomparable || e.after_anchor_id == incomparable
        ));
        assert!(client.snapshot("u2".into()).unwrap().anchors.is_empty());

        // Negative witnesses: relation failure rolls back anchor; no
        // inferred cycle, foreign-Universe edge or wrong revision source.
        let invalid_relation = RelationInput {
            id: "fiction-invalid-edge".into(), universe_id: universe.into(),
            before_anchor_id: "missing".into(),
            after_anchor_id: "fiction-ghost".into(),
            reason: "Explicit invented error".into(),
            source_revision_id: Some(historical.into()),
        };
        let mut ghost = AnchorInput {
            id: "fiction-ghost".into(), universe_id: universe.into(),
            time_kind: "relative".into(), calendar_id: None, event_entity_id: None,
            source_revision_id: Some(historical.into()), exact_label: None,
            window_start_text: None, window_end_text: None, precision_text: None,
        };
        assert!(matches!(
            client.create_anchor(ghost.clone(), Some(invalid_relation)),
            Err(ActorError::Domain(_))
        ));
        assert!(matches!(
            client.create_precedence(RelationInput {
                id: "fiction-reverse-cycle".into(), universe_id: universe.into(),
                before_anchor_id: expected_ids[1].clone(),
                after_anchor_id: expected_ids[0].clone(),
                reason: "Invented cycle".into(), source_revision_id: Some(historical.into()),
            }),
            Err(ActorError::Domain(_))
        ));
        ghost.universe_id = "u2".into();
        ghost.source_revision_id = None;
        assert!(matches!(
            client.create_anchor(ghost, Some(RelationInput {
                id: "fiction-cross-world".into(), universe_id: "u2".into(),
                before_anchor_id: expected_ids[0].clone(), after_anchor_id: "fiction-ghost".into(),
                reason: "Cross world rejected".into(), source_revision_id: None,
            })),
            Err(ActorError::Domain(_))
        ));
        let mut wrong_revision = AnchorInput {
            id: "fiction-bad-revision".into(), universe_id: universe.into(),
            time_kind: "relative".into(), calendar_id: None, event_entity_id: None,
            source_revision_id: Some("r2".into()), exact_label: None,
            window_start_text: None, window_end_text: None, precision_text: None,
        };
        assert!(matches!(
            client.create_anchor(wrong_revision.clone(), None), Err(ActorError::Domain(_))
        ));
        wrong_revision.source_revision_id = Some("absent-rev".into());
        assert!(matches!(
            client.create_anchor(wrong_revision, None), Err(ActorError::Domain(_))
        ));
        assert_eq!(client.snapshot(universe.into()).unwrap().current_anchor_ids, expected_ids);
        owner.shutdown().unwrap();
    }


    // P2n: two fictional novels contribute different immutable source revisions
    // to one partial world order. Preopened RAM v7 only; never a runtime writer.
    fn p2n_two_novels_invented_v7() -> Connection {
        let db = invented_v7();
        db.execute_batch(
            "INSERT INTO novels(id,universe_id,series_id,title,sort_order)
               VALUES ('n2','u1',NULL,'Other fictional novel',1),
                      ('n3','u2',NULL,'Foreign world novel',0);
             INSERT INTO chapters(id,novel_id,title,sort_order)
               VALUES ('c2','n2','Other fictional chapter',0),
                      ('c3','n3','Foreign fictional chapter',0);
             INSERT INTO scenes(id,chapter_id,title,sort_order)
               VALUES ('s2','c2','Other fictional scene',0),
                      ('s3','c3','Foreign fictional scene',0);
             INSERT INTO scene_text_revisions(id,scene_id,revision_number,content)
               VALUES ('r4','s2',1,'Earlier fiction in novel two'),
                      ('r5','s2',2,'Current fiction in novel two'),
                      ('r6','s3',1,'Foreign fiction');
             INSERT INTO scene_revision_heads(scene_id,revision_id)
               VALUES ('s2','r5'),('s3','r6');"
        ).unwrap();
        let current: String = db.query_row(
            "SELECT revision_id FROM scene_revision_heads WHERE scene_id='s2'",
            [], |row| row.get(0),
        ).unwrap();
        assert_eq!(current, "r5");
        db
    }

    #[test]
    fn p2n_two_novels_historical_sources_make_one_partial_world_order() {
        let owner = FixtureChronologyActor::from_preopened_invented_v7(
            p2n_two_novels_invented_v7(),
        ).unwrap();
        let client = owner.client();
        let first = anchor("novel-one-anchor", "u1");
        let mut second = anchor("novel-two-anchor", "u1");
        second.source_revision_id = Some("r4".into()); // r5 remains HEAD.
        let mut incomparable = anchor("independent-anchor", "u1");
        incomparable.source_revision_id = Some("r4".into());
        let mut foreign = anchor("foreign-anchor", "u2");
        foreign.source_revision_id = Some("r6".into());
        client.create_anchor(first, None).unwrap();
        client.create_anchor(second, None).unwrap();
        client.create_anchor(incomparable, None).unwrap();
        client.create_anchor(foreign, None).unwrap();
        let mut authored = before("cross-novel-before", "novel-one-anchor", "novel-two-anchor");
        authored.source_revision_id = Some("r4".into());
        client.create_precedence(authored).unwrap();

        let u1 = client.snapshot("u1".into()).unwrap();
        assert_eq!(u1.current_anchor_ids.len(), 3);
        assert_eq!(u1.current_precedence_ids, vec!["cross-novel-before"]);
        assert_eq!(u1.precedences.len(), 1);
        assert_eq!(u1.precedences[0].source_revision_id.as_deref(), Some("r4"));
        assert_eq!(u1.anchors.iter().find(|a| a.id=="novel-one-anchor")
            .unwrap().source_revision_id.as_deref(), Some("r2"));
        assert_eq!(u1.anchors.iter().find(|a| a.id=="novel-two-anchor")
            .unwrap().source_revision_id.as_deref(), Some("r4"));
        assert_eq!(u1.anchors.iter().find(|a| a.id=="independent-anchor")
            .unwrap().source_revision_id.as_deref(), Some("r4"));
        assert!(!u1.precedences.iter().any(|e|
            e.before_anchor_id=="independent-anchor" ||
            e.after_anchor_id=="independent-anchor"
        )); // Unrelated events are never made totally ordered.
        let u2 = client.snapshot("u2".into()).unwrap();
        assert_eq!(u2.current_anchor_ids, vec!["foreign-anchor"]);
        assert!(u2.precedences.is_empty());
        assert_eq!(u2.anchors[0].source_revision_id.as_deref(), Some("r6"));

        // A valid revision ID from ANOTHER universe must still be rejected.
        let mut wrong_source = anchor("wrong-source", "u1");
        wrong_source.source_revision_id = Some("r6".into());
        assert!(matches!(client.create_anchor(wrong_source, None),
                         Err(ActorError::Domain(_))));
        let mut foreign_edge = before("forbidden-cross-world",
                                      "novel-one-anchor","foreign-anchor");
        foreign_edge.source_revision_id = Some("r4".into());
        assert!(matches!(client.create_precedence(foreign_edge),
                         Err(ActorError::Domain(_))));
        assert_eq!(client.snapshot("u1".into()).unwrap().current_anchor_ids.len(), 3);
        assert_eq!(client.snapshot("u2".into()).unwrap().current_anchor_ids,
                   vec!["foreign-anchor"]);
        owner.shutdown().unwrap();
    }

    #[test]
    fn p2n_two_novels_historical_correction_preview_rolls_back_until_confirmed() {
        let db = p2n_two_novels_invented_v7();
        db.execute_batch(include_str!("../sql/m3_2_active_precedence_candidate.sql"))
            .unwrap();
        let owner = FixtureChronologyActor::from_preopened_invented_v7(db).unwrap();
        let client = owner.client();
        client.create_anchor(anchor("a-first-novel","u1"), None).unwrap();
        let mut second = anchor("b-second-novel","u1");
        second.source_revision_id = Some("r4".into());
        client.create_anchor(second, None).unwrap();
        let mut unrelated = anchor("c-unrelated","u1");
        unrelated.source_revision_id = Some("r4".into());
        client.create_anchor(unrelated, None).unwrap();
        let mut old = before("old-cross-novel","a-first-novel","b-second-novel");
        old.source_revision_id = Some("r4".into());
        client.create_precedence(old).unwrap();

        let preview = client.preview_atomic_correction(
            "preview-decision".into(), "restated-cross-novel".into(),
            "u1".into(), "old-cross-novel".into(),
            "b-second-novel".into(), "a-first-novel".into(),
            "Author-reviewed reverse relation".into(), Some("r4".into()),
        ).unwrap();
        let impact = preview.author_impact();
        assert_eq!(impact.removed.iter().map(|e| e.id.as_str()).collect::<Vec<_>>(),
                   vec!["old-cross-novel"]);
        assert_eq!(impact.added.iter().map(|e| e.id.as_str()).collect::<Vec<_>>(),
                   vec!["restated-cross-novel"]);
        assert!(impact.unchanged.is_empty());
        assert_eq!(client.snapshot("u1".into()).unwrap().current_precedence_ids,
                   vec!["old-cross-novel"]); // Preview cannot write.
        let before = client.p2d_active_graph("u1".into()).unwrap();
        assert_eq!(before.len(), 1);
        assert_eq!(before[0].id, "old-cross-novel");

        client.correct_precedence_atomically(
            "confirmed-decision".into(), "confirmed-cross-novel".into(),
            "u1".into(), "old-cross-novel".into(),
            "b-second-novel".into(), "a-first-novel".into(),
            "Separate human confirmation".into(), Some("r4".into()),
        ).unwrap();
        let after = client.p2d_active_graph("u1".into()).unwrap();
        assert_eq!(after.len(), 1);
        assert_eq!(after[0].id, "confirmed-cross-novel");
        assert_eq!(after[0].origin, "restatement");
        assert_eq!(after[0].before_anchor_id, "b-second-novel");
        let retained = client.snapshot("u1".into()).unwrap();
        assert_eq!(retained.precedences.len(), 1);
        assert_eq!(retained.precedences[0].id, "old-cross-novel");
        assert!(retained.current_precedence_ids.is_empty());
        assert_eq!(retained.current_anchor_ids.len(), 3);
        assert!(retained.anchors.iter().any(|a|
            a.id=="b-second-novel" && a.source_revision_id.as_deref()==Some("r4")
        ));
        assert_eq!(client.snapshot("u2".into()).unwrap().anchors.len(), 0);
        owner.shutdown().unwrap();
    }


    // P3h: this same immutable fictional Git JSON is parsed by independent TS
    // Vitest; Rust exercises a PREOPENED RAM SQLite actor, never an IPC bridge.
    #[test]
    fn p3h_shared_two_novel_golden_matches_ram_revision_owners_and_partial_order() {
        let spec: serde_json::Value = serde_json::from_str(include_str!(
            "../../fixtures/m32_p3h_two_novel_historical_contract_v1.json"
        )).unwrap();
        assert_eq!(spec["contract_version"].as_u64(), Some(1));
        assert_eq!(spec["data_origin"].as_str(),
                   Some("fictional_two_novel_cross_language_test_only"));
        assert_eq!(spec["operator_data_authorized"].as_bool(), Some(false));
        assert_eq!(spec["production_writer_admitted"].as_bool(), Some(false));
        assert_eq!(spec["real_g3_authorized"].as_bool(), Some(false));
        let world=spec["universe_id"].as_str().unwrap();
        assert_eq!(world,"u1");
        let novels=spec["novels"].as_array().unwrap();
        assert_eq!(novels.len(),2);
        let db=p2n_two_novels_invented_v7();
        for novel in novels {
            let history=novel["historical_revision_id"].as_str().unwrap();
            let (novel_id,scene_id,head):(String,String,String)=db.query_row(
                "SELECT n.id,s.id,h.revision_id
                 FROM scene_text_revisions r
                 JOIN scenes s ON s.id=r.scene_id
                 JOIN chapters c ON c.id=s.chapter_id
                 JOIN novels n ON n.id=c.novel_id
                 JOIN scene_revision_heads h ON h.scene_id=s.id
                 WHERE r.id=?1",
                rusqlite::params![history],
                |row|Ok((row.get(0)?,row.get(1)?,row.get(2)?))
            ).unwrap();
            assert_eq!(novel_id,novel["novel_id"].as_str().unwrap());
            assert_eq!(scene_id,novel["scene_id"].as_str().unwrap());
            assert_eq!(head,novel["current_head_revision_id"].as_str().unwrap());
            assert_ne!(head,history,"historical source must differ from HEAD");
            assert_eq!(novel["universe_id"].as_str(),Some(world));
        }
        let owner=FixtureChronologyActor::from_preopened_invented_v7(db).unwrap();
        let client=owner.client();
        for novel in novels {
            let name=novel["anchor_id"].as_str().unwrap();
            let rev=novel["historical_revision_id"].as_str().unwrap();
            let mut input=anchor(name,world);
            input.source_revision_id=Some(rev.into());
            client.create_anchor(input,None).unwrap();
        }
        let independent=spec["incomparable"]["anchor_id"].as_str().unwrap();
        let mut other=anchor(independent,world);
        other.source_revision_id=Some(
            spec["incomparable"]["source_revision_id"].as_str().unwrap().into()
        );
        client.create_anchor(other,None).unwrap();
        let p=&spec["precedence"];
        let mut relation=before(p["id"].as_str().unwrap(),
                                p["before_anchor_id"].as_str().unwrap(),
                                p["after_anchor_id"].as_str().unwrap());
        relation.source_revision_id=Some(p["source_revision_id"].as_str().unwrap().into());
        client.create_precedence(relation).unwrap();
        let view=client.snapshot(world.into()).unwrap();
        assert_eq!(view.current_anchor_ids.len(),3);
        assert_eq!(view.precedences.len(),1);
        assert_eq!(view.current_precedence_ids,vec![p["id"].as_str().unwrap()]);
        for novel in novels {
            let name=novel["anchor_id"].as_str().unwrap();
            let rev=novel["historical_revision_id"].as_str().unwrap();
            assert_eq!(view.anchors.iter().find(|a|a.id==name).unwrap()
                       .source_revision_id.as_deref(),Some(rev));
        }
        assert!(!view.precedences.iter().any(|edge|
            edge.before_anchor_id==independent || edge.after_anchor_id==independent
        ),"an incomparable fictional anchor must remain unordered");
        let mut forged=anchor("foreign-revision-rejected",world);
        forged.source_revision_id=Some(
            spec["foreign"]["source_revision_id"].as_str().unwrap().into()
        );
        assert!(matches!(client.create_anchor(forged,None),Err(ActorError::Domain(_))));
        assert!(client.snapshot(spec["foreign"]["universe_id"].as_str().unwrap().into())
                .unwrap().anchors.is_empty());
        owner.shutdown().unwrap();
    }
}
