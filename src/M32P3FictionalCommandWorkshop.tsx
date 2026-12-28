import M32FictionalPersistenceNotice from "./m32FictionalPersistenceNotice";
import { useEffect, useId, useMemo, useRef, useState, type FormEvent, type ReactElement } from "react";
import M32ChronologyPreview from "./M32ChronologyPreview";
import type { M32ChronologyProjection, M32TimeKind } from "./M32ChronologyPreview";
import { previewFictionalCorrection, type FictionalRevision } from "./m32FictionalManualChronology";
import {
  P3_NEW_ANCHOR, createP3Session,
  readP3FictionalSnapshot, startP3FictionalState,
  type P3Command, type P3EventPage, type P3EventPageQuery, type P3FictionalPageReader, type P3State,
} from "./m32P3FictionalCommandContract";

// Only requests encoded by the local session reach this reader. These sample
// events are independent of the draft, its anchors and its command history.
const sampleEvents = new Map<string, P3EventPage["events"]>([
  ["fiction-world-one", [
    { id: "port-01", name: "Arrivée des voiliers" },
    { id: "port-02", name: "Ouverture des écluses" },
    { id: "port-03", name: "Fête des lanternes" },
  ]],
  ["fiction-world-two", [
    { id: "col-01", name: "Traversée du col" },
  ]],
]);

function SampleEvents({ session, state }: {
  session: ReturnType<typeof createP3Session>;
  state: P3State;
}): ReactElement {
  const [page, setPage] = useState<P3EventPage | null>(null);
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  const universe = state.draft.snapshot.universe_id;
  const pending = useRef<AbortController | null>(null);
  useEffect(() => () => {
    pending.current?.abort();
    pending.current = null;
  }, []);
  // Lazily bind one snapshot per panel and state. No reader is registered
  // during render, and a new generation never reuses a previous reader.
  const readPage = useMemo(() => {
    let reader: P3FictionalPageReader | undefined;
    return (query: P3EventPageQuery, signal: AbortSignal) => {
      reader ??= session.createSampleReader(state, sampleEvents);
      return session.readEventPage(state, query, reader, signal);
    };
  }, [session, state]);
  async function read() {
    if (pending.current) return;
    const controller = new AbortController();
    pending.current = controller;
    setBusy(true);
    setFailed(false);
    try {
      const after_id = page?.has_more ? page.events[page.events.length - 1].id : null;
      const query: P3EventPageQuery = { kind: "list_events", universe_id: universe, after_id, limit: 2 };
      const next = await readPage(query, controller.signal);
      if (pending.current === controller) setPage(next);
    } catch {
      if (pending.current === controller) setFailed(true);
    } finally {
      if (pending.current === controller) {
        pending.current = null;
        setBusy(false);
      }
    }
  }
  return <section aria-label="Événements fictifs en lecture seule">
    <button type="button" disabled={busy} onClick={read}>
      {busy ? "Lecture en cours…" : !page ? "Lire les événements fictifs" :
        page.has_more ? "Page suivante" : "Revenir au début"}
    </button>
    <div aria-live="polite">
      {failed && <p>Lecture impossible. Réessayez ou réinitialisez les données fictives.</p>}
      {page && <>
        <p>Exemples indépendants du brouillon, classés par identifiant.</p>
        <ul>{page.events.map(e => <li key={e.id}>{e.name}</li>)}</ul>
        {!page.has_more && <p>Fin des événements fictifs.</p>}
      </>}
    </div>
  </section>;
}

/** P3a: browser-only rehearsal of the P2b command vocabulary.
 * NOT a Rust bridge or production application route. No IPC, fetch,
 * storage, SQLite, real user data, persistence or inferred chronology.
 */
function FictionalPanel({ initial, revisions }: {
  initial: M32ChronologyProjection;
  revisions: readonly FictionalRevision[];
}): ReactElement {
  const id = useId();
  const [state, setState] = useState(() => startP3FictionalState(initial, revisions));
  const [session] = useState(() => createP3Session(state));
  const [pageGeneration, setPageGeneration] = useState(0);
  const [sessionClosed, setSessionClosed] = useState(false);
  const [kind, setKind] = useState<M32TimeKind>("unknown");
  const [calendar, setCalendar] = useState("");
  const [label, setLabel] = useState("");
  const [precision, setPrecision] = useState("");
  const [revision, setRevision] = useState("");
  const [relativeTo, setRelativeTo] = useState("");
  const [direction, setDirection] = useState<"none" | "existing_before_new" | "new_before_existing">("none");
  const [reason, setReason] = useState("");
  const [firstAnchor, setFirstAnchor] = useState("");
  const [secondAnchor, setSecondAnchor] = useState("");
  const [standaloneReason, setStandaloneReason] = useState("");
  const [revokeId, setRevokeId] = useState("");
  const [revokeReason, setRevokeReason] = useState("");
  const [correctionAnchor, setCorrectionAnchor] = useState("");
  const [correctionKind, setCorrectionKind] = useState<M32TimeKind>("unknown");
  const [correctionCalendar, setCorrectionCalendar] = useState("");
  const [correctionLabel, setCorrectionLabel] = useState("");
  const [correctionPrecision, setCorrectionPrecision] = useState("");
  const [message, setMessage] = useState("Aucune commande lancée.");
  const [error, setError] = useState(false);
  const snapshot = readP3FictionalSnapshot(state, initial.universe_id);
  const active = snapshot.anchors.filter(a => a.status === "current");
  const activeRelations = snapshot.precedences.filter(e => e.status === "current");
  const historicalAnchors = snapshot.anchors.filter(a =>
    a.status === "superseded" || a.status === "revoked");
  const historicalRelations = snapshot.precedences.filter(e => e.status === "revoked");
  const correctionPreview = previewFictionalCorrection(state.draft, correctionAnchor);
  function execute(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    try {
      const historical = revisions.find(r => r.revision_id === revision);
      if (revision && !historical) throw new Error("Révision historique inconnue");
      if (direction !== "none" && !relativeTo) throw new Error("Choisir une ancre existante");
      const relation = direction === "none" ? null : {
        before_anchor_id: direction === "existing_before_new" ? relativeTo : P3_NEW_ANCHOR,
        after_anchor_id: direction === "existing_before_new" ? P3_NEW_ANCHOR : relativeTo,
        reason,
      };
      const command: P3Command = {
        kind: "create_anchor_with_optional_relation",
        universe_id: initial.universe_id,
        time: {
          kind, calendar, label, precision,
          source_revision_id: historical?.revision_id ?? null,
          source_scene_id: historical?.scene_id ?? null,
        },
        relation,
      };
      const next = session.begin(state).commit(command);
      setState(next);
      setError(false);
      setMessage("Commande fictive acceptée en mémoire : aucune écriture SQLite.");
    } catch (cause) {
      setError(true);
      setMessage(cause instanceof Error ? cause.message : "Commande fictive refusée");
    }
  }
  function executeStandalone(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    try {
      if (!firstAnchor || !secondAnchor || firstAnchor === secondAnchor) {
        throw new Error("Choisir deux ancres distinctes du même Univers fictif");
      }
      const next = session.begin(state).commit({
        kind: "create_precedence",
        universe_id: initial.universe_id,
        relation: {
          before_anchor_id: firstAnchor,
          after_anchor_id: secondAnchor,
          reason: standaloneReason,
        },
      });
      setState(next);
      setError(false);
      setMessage("Lien fictif accepté en mémoire ; aucune sauvegarde ni déduction automatique.");
      setStandaloneReason("");
    } catch (cause) {
      setError(true);
      setMessage(cause instanceof Error ? cause.message : "Lien fictif refusé");
    }
  }
  function executeRevocation(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    try {
      const next = session.begin(state).commit({
        kind: "revoke_precedence", universe_id: initial.universe_id,
        precedence_id: revokeId, reason: revokeReason,
      });
      setState(next);
      setRevokeId("");
      setRevokeReason("");
      setError(false);
      setMessage("Relation fictive révoquée : historique conservé en mémoire.");
    } catch (cause) {
      setError(true);
      setMessage(cause instanceof Error ? cause.message : "Révocation fictive refusée");
    }
  }
  function executeCorrection(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    try {
      if (correctionPreview.verdict !== "allowed") {
        throw new Error(correctionPreview.reason);
      }
      const next = session.begin(state).commit({
        kind: "supersede_anchor", universe_id: initial.universe_id,
        anchor_id: correctionAnchor,
        time: { kind: correctionKind, calendar: correctionCalendar,
          label: correctionLabel, precision: correctionPrecision },
      });
      setState(next);
      setCorrectionAnchor("");
      setCorrectionKind("unknown");
      setCorrectionCalendar("");
      setCorrectionLabel("");
      setCorrectionPrecision("");
      setError(false);
      setMessage("Ancre fictive remplacée : ancienne version et provenance conservées.");
    } catch (cause) {
      setError(true);
      setMessage(cause instanceof Error ? cause.message : "Correction fictive refusée");
    }
  }
  return <section aria-label="P3a atelier de commandes de chronologie fictive">
    <h2>Créer une date dans le monde fictif — contrat P3a</h2>
    <M32FictionalPersistenceNotice />
    <p><strong>Simulation navigateur exclusivement.</strong> Cette interface
      ne communique pas avec Rust et ne sauvegarde aucune modification.</p>
    <p>Univers explicite : <code>{snapshot.universe_id}</code>.
      Temps du monde, narration et révélation au lecteur restent distincts.</p>
    <form aria-label="Commande temporelle fictive" onSubmit={execute}>
      <button type="button" disabled={sessionClosed} onClick={() => {
        try {
          session.close(state);
          setSessionClosed(true);
          setError(false);
          setMessage("Session fictive fermée. Journal conservé en mémoire ; réinitialisez les données fictives pour reprendre.");
        } catch (cause) {
          setError(true);
          setMessage(cause instanceof Error ? cause.message : "Fermeture fictive refusée");
        }
      }}>Fermer la session fictive</button>
      <button type="button" onClick={() => {
        setState(session.reset(initial, revisions));
        setPageGeneration(generation => generation + 1);
        setSessionClosed(false);
        setError(false); setMessage("Données fictives réinitialisées.");
        setKind("unknown");
        setCalendar("");
        setLabel("");
        setPrecision("");
        setRelativeTo(""); setDirection("none"); setReason(""); setRevision("");
        setFirstAnchor(""); setSecondAnchor(""); setStandaloneReason("");
        setRevokeId(""); setRevokeReason("");
        setCorrectionAnchor(""); setCorrectionKind("unknown");
        setCorrectionCalendar(""); setCorrectionLabel(""); setCorrectionPrecision("");
      }}>Réinitialiser les données fictives</button>
      {!sessionClosed && sampleEvents.has(snapshot.universe_id) &&
        <SampleEvents key={pageGeneration} session={session} state={state} />}
      {sessionClosed && <p>Session fictive fermée : consultation seule jusqu'à la réinitialisation.</p>}
      <label htmlFor={id + "-kind"}>Nature du temps dans le monde</label>
      <select id={id + "-kind"} value={kind}
        onChange={e => setKind(e.currentTarget.value as M32TimeKind)}>
        <option value="unknown">Inconnue</option>
        <option value="relative">Relative</option>
        <option value="approximate">Approximative</option>
        <option value="exact">Exacte dans le calendrier fictif</option>
      </select>
      {(kind === "exact" || kind === "approximate") && <>
        <label htmlFor={id + "-calendar"}>Calendrier inventé</label>
        <input id={id + "-calendar"} value={calendar}
          maxLength={160} onChange={e => setCalendar(e.currentTarget.value)} />
      </>}
      {kind === "exact" && <>
        <label htmlFor={id + "-label"}>Étiquette du temps exact fictif</label>
        <input id={id + "-label"} value={label}
          maxLength={160} onChange={e => setLabel(e.currentTarget.value)} />
      </>}
      {kind === "approximate" && <>
        <label htmlFor={id + "-precision"}>Précision fictive</label>
        <input id={id + "-precision"} value={precision}
          maxLength={160} onChange={e => setPrecision(e.currentTarget.value)} />
      </>}
      <label htmlFor={id + "-revision"}>Révision narrative historique (choix manuel)</label>
      <select id={id + "-revision"} value={revision}
        onChange={e => setRevision(e.currentTarget.value)}>
        <option value="">Aucune révision liée</option>
        {revisions.filter(r => r.universe_id === snapshot.universe_id)
          .map(r => <option key={r.revision_id} value={r.revision_id}>
            {r.revision_label} — {r.revision_id}
          </option>)}
      </select>
      <label htmlFor={id + "-direction"}>Lien temporel facultatif avec l'ancre créée</label>
      <select id={id + "-direction"} value={direction}
        onChange={e => setDirection(e.currentTarget.value as typeof direction)}>
        <option value="none">Sans lien : ordre indéterminé</option>
        <option value="existing_before_new">Une ancre existante précède la nouvelle</option>
        <option value="new_before_existing">La nouvelle précède une ancre existante</option>
      </select>
      {direction !== "none" && <>
        <label htmlFor={id + "-relative"}>Ancre existante explicitement choisie</label>
        <select id={id + "-relative"} value={relativeTo}
          onChange={e => setRelativeTo(e.currentTarget.value)}>
          <option value="">Choisir une ancre</option>
          {active.map(a => <option key={a.id} value={a.id}>{a.id}</option>)}
        </select>
        <label htmlFor={id + "-reason"}>Justification humaine du lien</label>
        <input id={id + "-reason"} value={reason} maxLength={160}
          onChange={e => setReason(e.currentTarget.value)} />
      </>}
      <button type="submit">Exécuter la commande fictive en mémoire</button>

    </form>
    <section aria-label="P3c lien temporel entre deux ancres existantes">
      <h3>Relier deux dates déjà créées</h3>
      <p>Le lien avant / après est une décision humaine. Sans lien, leur ordre
        reste inconnu ; la disposition de la liste ne signifie pas un ordre temporel.</p>
      <form aria-label="Relation autonome entre ancres fictives" onSubmit={executeStandalone}>
        <label htmlFor={id + "-before"}>Ancre précédant l'autre</label>
        <select id={id + "-before"} value={firstAnchor}
          onChange={e => setFirstAnchor(e.currentTarget.value)}>
          <option value="">Choisir une ancre</option>
          {active.map(a => <option key={a.id} value={a.id}>{a.id}</option>)}
        </select>
        <label htmlFor={id + "-after"}>Ancre suivante</label>
        <select id={id + "-after"} value={secondAnchor}
          onChange={e => setSecondAnchor(e.currentTarget.value)}>
          <option value="">Choisir une ancre</option>
          {active.map(a => <option key={a.id} value={a.id}>{a.id}</option>)}
        </select>
        <label htmlFor={id + "-why"}>Raison humaine explicite</label>
        <input id={id + "-why"} value={standaloneReason} maxLength={160}
          onChange={e => setStandaloneReason(e.currentTarget.value)} />
        <button type="submit">Créer le lien fictif sans nouvelle date</button>
      </form>
    </section>
    <section aria-label="P3d révocation explicite fictive">
      <h3>Retirer un lien déclaré sans effacer son historique</h3>
      <p>Une relation est révoquée seulement sur décision humaine motivée.</p>
      <form aria-label="Révocation de lien temporel fictif" onSubmit={executeRevocation}>
        <label htmlFor={id + "-revoke"}>Relation en vigueur à révoquer</label>
        <select id={id + "-revoke"} value={revokeId}
          onChange={e => setRevokeId(e.currentTarget.value)}>
          <option value="">Choisir une relation</option>
          {activeRelations.map(e => <option key={e.id} value={e.id}>
            {e.before_anchor_id} avant {e.after_anchor_id} ({e.id})
          </option>)}
        </select>
        <label htmlFor={id + "-revoke-reason"}>Justification de la révocation</label>
        <input id={id + "-revoke-reason"} maxLength={160} value={revokeReason}
          onChange={e => setRevokeReason(e.currentTarget.value)} />
        <button type="submit">Révoquer explicitement le lien fictif</button>
      </form>
    </section>
    <section aria-label="P3d correction historique fictive">
      <h3>Corriger une date sans supprimer l'ancienne version</h3>
      <p>Les relations actives bloquent la correction : il faut d'abord les révoquer
        explicitement. La révision narrative source est conservée.</p>
      <form aria-label="Correction d'ancre temporelle fictive" onSubmit={executeCorrection}>
        <label htmlFor={id + "-correct-anchor"}>Ancre en vigueur à remplacer</label>
        <select id={id + "-correct-anchor"} value={correctionAnchor}
          onChange={e => setCorrectionAnchor(e.currentTarget.value)}>
          <option value="">Choisir une ancre</option>
          {active.map(a => <option key={a.id} value={a.id}>{a.id}</option>)}
        </select>
        <p>Contrôle avant correction : {correctionPreview.reason}</p>
        <label htmlFor={id + "-correct-kind"}>Nouvelle nature du temps</label>
        <select id={id + "-correct-kind"} value={correctionKind}
          onChange={e => setCorrectionKind(e.currentTarget.value as M32TimeKind)}>
          <option value="unknown">Inconnue</option>
          <option value="relative">Relative</option>
          <option value="approximate">Approximative</option>
          <option value="exact">Exacte dans un calendrier fictif</option>
        </select>
        {(correctionKind === "exact" || correctionKind === "approximate") && <>
          <label htmlFor={id + "-correct-calendar"}>Calendrier fictif de remplacement</label>
          <input id={id + "-correct-calendar"} maxLength={160}
            value={correctionCalendar}
            onChange={e => setCorrectionCalendar(e.currentTarget.value)} />
        </>}
        {correctionKind === "exact" && <>
          <label htmlFor={id + "-correct-label"}>Nouvelle étiquette de date</label>
          <input id={id + "-correct-label"} maxLength={160} value={correctionLabel}
            onChange={e => setCorrectionLabel(e.currentTarget.value)} />
        </>}
        {correctionKind === "approximate" && <>
          <label htmlFor={id + "-correct-precision"}>Nouvelle précision approximative</label>
          <input id={id + "-correct-precision"} maxLength={160}
            value={correctionPrecision}
            onChange={e => setCorrectionPrecision(e.currentTarget.value)} />
        </>}
        <button type="submit">Remplacer l'ancre fictive et conserver l'historique</button>
      </form>
    </section>
    <p role={error ? "alert" : "status"}>{message}</p>
    <section aria-label="Résultat des commandes fictives">
      <h3>État local non enregistré</h3>
      <p>{state.commands_committed} commande(s), {active.length} ancre(s) en vigueur,
        {snapshot.precedences.filter(e => e.status === "current").length} relation(s) explicites.</p>
      <ul>{active.slice(-8).map(a => <li key={a.id}>
        <code>{a.id}</code> — {a.time_kind} —
        révision source : <code>{a.source_revision_id ?? "aucune"}</code>
      </li>)}</ul>
      <ol>{snapshot.precedences.filter(e => e.status === "current")
        .slice(-8).map(e => <li key={e.id}>
          <code>{e.before_anchor_id}</code> avant <code>{e.after_anchor_id}</code> :
          {" "}{e.reason}
        </li>)}</ol>
    </section>
    <section aria-label="P3e historique consultable des décisions fictives">
      <h3>Historique des corrections et des relations retirées</h3>
      <p>Consultation seule de la mémoire fictive : les versions remplacées et les
        liens révoqués restent visibles, sans être présentés comme des faits actuels.
        Les actions refusées ne sont pas consignées comme des changements acceptés.</p>
      <h4>Ancres historiques</h4>
      <ul aria-label="Ancres fictives archivées">
        {historicalAnchors.map(a => <li key={a.id}>
          <code>{a.id}</code> — statut historique : {a.status} —
          révision source conservée : <code>{a.source_revision_id ?? "aucune"}</code>
        </li>)}
      </ul>
      <h4>Relations révoquées</h4>
      <ul aria-label="Relations fictives archivées">
        {historicalRelations.map(e => <li key={e.id}>
          <code>{e.id}</code> — {e.before_anchor_id} avant {e.after_anchor_id} —
          relation révoquée — justification initiale : {e.reason}
        </li>)}
      </ul>
      <h4>Journal des actions acceptées dans cette session</h4>
      <ol aria-label="Journal fictif des actions acceptées">
        {state.draft.audit.map((entry, i) => <li key={i}>
          <code>{entry.action}</code> — <code>{entry.id}</code> — {entry.explanation}
        </li>)}
      </ol>
      <p>Aucun historique n'est enregistré sur disque. La fermeture conserve le journal dans ce panneau ; la réinitialisation ou le départ du panneau l'efface.</p>
    </section>
    <M32ChronologyPreview expectedUniverseId={snapshot.universe_id} snapshot={snapshot} />
    <p>Les commandes de cette page sont simulées par un réducteur TypeScript.
      L'acteur Rust P2b reste un test isolé, non raccordé à cette interface.</p>
  </section>;
}
export default function M32P3FictionalCommandWorkshop({
  initial, revisions,
}: {
  initial: M32ChronologyProjection;
  revisions: readonly FictionalRevision[];
}): ReactElement {
  try {
    startP3FictionalState(initial, revisions);
  } catch {
    return <section role="alert" aria-label="Atelier P3a refusé">
      Données fictives invalides ou Univers incompatible. Aucune commande possible. Rechargez un univers fictif valide.
    </section>;
  }
  return <FictionalPanel key={initial.universe_id} initial={initial} revisions={revisions} />;
}
