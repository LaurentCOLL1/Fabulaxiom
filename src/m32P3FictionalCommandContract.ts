/**
 * P3a: typed COMMAND CONTRACT REHEARSAL only, mirroring the fixture-only Rust
 * P2b vocabulary without invoking Rust, Tauri, the network or disk.
 * This pure reducer operates ONLY on synthetic React memory drafts.
 * It is NOT an IPC adapter, production admission or SQLite persistence.
 */
import {
  createFictionalAnchor, createFictionalPrecedence, inspectFictionalDraft,
  revokeFictionalPrecedence, supersedeFictionalAnchor,
  startFictionalDraft,
  type FictionalDraft, type FictionalRevision, type FictionalTimeInput,
} from "./m32FictionalManualChronology";
import type { M32ChronologyProjection } from "./M32ChronologyPreview";

export const P3_NEW_ANCHOR = "$new" as const;
export type P3Relation = Readonly<{
  before_anchor_id: string;
  after_anchor_id: string;
  reason: string;
}>;
export type P3Command =
  | Readonly<{
      kind: "create_anchor_with_optional_relation";
      universe_id: string;
      time: FictionalTimeInput;
      relation: P3Relation | null;
    }>
  | Readonly<{
      kind: "create_precedence";
      universe_id: string;
      relation: P3Relation;
    }>
  | Readonly<{
      kind: "revoke_precedence";
      universe_id: string;
      precedence_id: string;
      reason: string;
    }>
  | Readonly<{
      kind: "supersede_anchor";
      universe_id: string;
      anchor_id: string;
      time: FictionalTimeInput;
    }>;
export type P3State = Readonly<{
  draft: FictionalDraft;
  data_origin: "fictional_browser_memory_only";
  real_g3_authorized: false;
  commands_committed: number;
}>;
function refuse(message: string): never {
  throw new Error("P3 fictif : " + message);
}
const MAX_COMMANDS = 4096;
function verified(state: P3State, universe: string): FictionalDraft {
  if (state?.data_origin !== "fictional_browser_memory_only" ||
      state.real_g3_authorized !== false ||
      !Number.isSafeInteger(state.commands_committed) ||
      state.commands_committed < 0 || state.commands_committed > MAX_COMMANDS)
    return refuse("origine ou autorisation invalide");
  const draft = inspectFictionalDraft(state.draft);
  if (draft.snapshot.universe_id !== universe || !universe.startsWith("fiction-"))
    return refuse("Univers étranger ou réel. Rechargez l’univers fictif de la commande.");
  return draft;
}
export function startP3FictionalState(
  snapshot: M32ChronologyProjection, revisions: readonly FictionalRevision[] = [],
): P3State {
  const draft = startFictionalDraft(snapshot, revisions);
  return { draft, data_origin: "fictional_browser_memory_only",
    real_g3_authorized: false, commands_committed: 0 };
}
export function readP3FictionalSnapshot(
  state: P3State, universe_id: string,
): M32ChronologyProjection {
  return verified(state, universe_id).snapshot;
}
// TypeScript's structural types allow extra properties on an assigned object.
// Only plain data is accepted. Never echo a rejected field or read a getter.
function requireFields(value: unknown, required: string[], optional: string[] = []): void {
  if (!value || typeof value !== "object" ||
      (Object.getPrototypeOf(value) !== Object.prototype && Object.getPrototypeOf(value) !== null))
    refuse("Format de commande invalide.");
  const keys = Reflect.ownKeys(value);
  if (required.some(key => !keys.includes(key))) refuse("Champ obligatoire absent.");
  for (const key of keys) {
    const field = Object.getOwnPropertyDescriptor(value, key);
    if (typeof key !== "string" || (!required.includes(key) && !optional.includes(key)) ||
        !field?.enumerable || !("value" in field))
      refuse("Champ de commande non autorisé.");
  }
}

function validId(id: unknown): id is string {
  return typeof id === "string" && id.length > 0 && id.length <= 160 && !/[^a-zA-Z0-9_-]/.test(id);
}

export type P3EventPageQuery = Readonly<{
  kind: "list_events";
  universe_id: string;
  after_id: string | null;
  limit: number;
}>;

// Copy only validated scalars, without passing a session token or an object
// owned by the caller across the fictional command boundary.
function eventPageQuery(state: P3State, input: unknown): P3EventPageQuery {
  requireFields(input, ["kind", "universe_id", "after_id", "limit"]);
  const { kind, universe_id, after_id, limit } = input as Record<string, unknown>;
  if (kind !== "list_events" || !validId(universe_id) ||
      (after_id !== null && !validId(after_id)) ||
      typeof limit !== "number" || !Number.isInteger(limit) || limit < 1 || limit > 32)
    return refuse("Demande de page invalide.");
  verified(state, universe_id);
  return { kind, universe_id, after_id, limit };
}

export type P3EventPage = Readonly<{
  events: readonly Readonly<{ id: string; name: string }>[];
  has_more: boolean;
}>;

// A read-only adapter for the synthetic lab. Only the bytes belong to the
// request. The abort signal is local and is never part of the envelope.
export type P3FictionalPageReader = (
  request: Uint8Array, signal: AbortSignal,
) => Promise<ArrayBuffer>;

// Only the string entry point needs to measure UTF-8. Both binary paths
// already check the byte count before a strict decode.
function decodePageJson(value: unknown): unknown {
  if (typeof value !== "string" || value.length > 32768 ||
      new TextEncoder().encode(value).length > 32768)
    return refuse("Taille de réponse invalide.");
  return parseBoundedPageJson(value);
}

function parseBoundedPageJson(value: string): unknown {
  try {
    const decoded: unknown = JSON.parse(value);
    // Duplicate keys and alternate representations must not be normalized away.
    if (JSON.stringify(decoded) === value) return decoded;
  } catch {
    // Report only a fixed message below.
  }
  return refuse("Réponse JSON invalide.");
}

// Only a bounded, ordinary ArrayBuffer can stand in for a raw reply.
// Keep any BOM visible so the compact JSON check rejects it.
function decodePageBytes(value: unknown): unknown {
  if (!(value instanceof ArrayBuffer)) return refuse("Réponse binaire invalide.");
  let text: string;
  try {
    const view = new DataView(value);
    if (view.byteLength > 32768) throw new RangeError();
    text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(view);
  } catch {
    return refuse("Réponse binaire invalide.");
  }
  return parseBoundedPageJson(text);
}

function copyEvent(events: readonly unknown[], index: number) {
  const field = Object.getOwnPropertyDescriptor(events, String(index));
  if (!field?.enumerable || !("value" in field)) return refuse("Événement invalide.");
  requireFields(field.value, ["id", "name"]);
  const { id, name } = field.value as Record<string, unknown>;
  if (!validId(id) ||
      typeof name !== "string" || name.length < 1 || name.length > 160 ||
      /[\u0000-\u001f\u007f-\u009f\ud800-\udfff]/u.test(name))
    return refuse("Événement invalide ou hors ordre.");
  return Object.freeze({ id, name });
}

// Correlation only, never authority. Do not recycle numbers across resets
// or panels in this JS module. No session credential crosses the boundary.
let lastPageRequest = 0;
function eventPageReply(
  state: P3State, expected: P3EventPageQuery, requestId: number, value: unknown,
): P3EventPage {
  requireFields(value, ["request_id", "query", "page"]);
  const reply = value as { request_id: unknown; query: unknown; page: unknown };
  if (reply.request_id !== requestId)
    return refuse("Réponse périmée ou destinée à une autre demande.");
  const echo = eventPageQuery(state, reply.query);
  if (echo.universe_id !== expected.universe_id || echo.after_id !== expected.after_id ||
      echo.limit !== expected.limit)
    return refuse("Réponse à une autre demande.");
  requireFields(reply.page, ["events", "has_more"]);
  const { events, has_more } = reply.page as Record<string, unknown>;
  if (!Array.isArray(events) || Object.getPrototypeOf(events) !== Array.prototype ||
      events.length > expected.limit || typeof has_more !== "boolean" ||
      (has_more && events.length !== expected.limit) ||
      Reflect.ownKeys(events).length !== events.length + 1)
    return refuse("Page d’événements invalide.");
  const copied: { id: string; name: string }[] = [];
  let previous = expected.after_id;
  for (let index = 0; index < events.length; ++index) {
    const row = copyEvent(events, index);
    if (previous !== null && row.id <= previous)
      return refuse("Événement invalide ou hors ordre.");
    copied.push(row);
    previous = row.id;
  }
  return Object.freeze({ events: Object.freeze(copied), has_more });
}

// Even two panels created with the very same initial object have distinct
// generations. This identity never becomes part of either JSON envelope.
type SampleGeneration = {
  readers: WeakMap<P3FictionalPageReader, P3FictionalPageReader> | null;
};
const sampleOwners = new WeakMap<P3FictionalPageReader, SampleGeneration>();

// A caller may keep an old handle. Its closure must not capture the session,
// the snapshot, or the implementation that holds the sorted catalog.
function sampleHandle(): P3FictionalPageReader {
  const handle: P3FictionalPageReader = async (bytes, signal) => {
    const read = sampleOwners.get(handle)?.readers?.get(handle);
    if (!read) return refuse("Lecteur fictif périmé.");
    return read(bytes, signal);
  };
  return handle;
}

// Bind trusted, invented rows before decoding any request. An envelope
// cannot select another collection, even when both worlds are in the lab.
function createP3SampleReader(
  state: P3State, catalog: ReadonlyMap<string, P3EventPage["events"]>,
  claim: (raw: string) => void,
): P3FictionalPageReader {
  const universe = state.draft.snapshot.universe_id;
  const source = catalog.get(universe);
  if (!source) return refuse("Univers fictif indisponible.");
  // Same local ceiling as the fictional event notebook. Reject before
  // touching any row or allocating the snapshot, including for sparse arrays.
  if (!Array.isArray(source) || source.length > 512)
    return refuse("Taille du catalogue fictif invalide.");
  const rows = Array.from({ length: source.length }, (_, i) => copyEvent(source, i))
    .sort((a, b) => a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
  if (rows.some((row, i) => i > 0 && rows[i - 1].id === row.id))
    return refuse("Identifiant fictif dupliqué.");

  return async (bytes, signal) => {
    if (signal.aborted) return refuse("Lecture fictive refusée.");
    let raw: string;
    try {
      if (!(bytes instanceof Uint8Array)) throw new TypeError();
      // Measure and decode the same slice, even for a nonzero byte offset.
      const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
      if (view.byteLength > 512) throw new RangeError();
      raw = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(view);
    } catch {
      return refuse("Demande binaire invalide.");
    }
    const input = parseBoundedPageJson(raw);
    requireFields(input, ["request_id", "query"]);
    const request = input as Record<string, unknown>;
    const request_id = request.request_id;
    const query = eventPageQuery(state, request.query);
    if (typeof request_id !== "number" || !Number.isSafeInteger(request_id) || request_id < 1 ||
        query.universe_id !== universe || JSON.stringify({ request_id, query }) !== raw)
      return refuse("Demande de page invalide.");

    claim(raw);

    // Same strict ID boundary as the Rust fixture. The cursor need not
    // still exist, and two different events may have the same title.
    const { after_id, limit } = query;
    let start = 0;
    if (after_id !== null) {
      // Upper bound also handles a missing cursor and the end of the catalog.
      let end = rows.length;
      while (start < end) {
        const mid = Math.floor((start + end) / 2);
        if (rows[mid].id <= after_id) start = mid + 1;
        else end = mid;
      }
    }
    const events = rows.slice(start, start + limit);
    const page = { events, has_more: start + events.length < rows.length };
    const reply = { request_id, query, page };
    eventPageReply(state, query, request_id, reply);
    const encoded = new TextEncoder().encode(JSON.stringify(reply));
    if (encoded.byteLength > 32768) return refuse("Taille de réponse invalide.");
    return encoded.buffer;
  };
}

// Keep the UTF-16 length limit. In Unicode mode a valid pair is a single
// code point outside the surrogate range, so only isolated halves fail.
function isBoundedText(value: unknown): value is string {
  return typeof value === "string" && value.length <= 160 && !/[\ud800-\udfff]/u.test(value);
}

function boundedText(value: unknown): void {
  if (!isBoundedText(value))
    refuse("Texte de commande invalide ou trop long.");
}

function checkTime(time: FictionalTimeInput): void {
  requireFields(time, ["kind", "calendar", "label", "precision"],
    ["source_revision_id", "source_scene_id"]);
  for (const value of [time.kind, time.calendar, time.label, time.precision]) boundedText(value);
  for (const ref of [time.source_revision_id, time.source_scene_id]) {
    if (ref !== undefined && ref !== null) boundedText(ref);
  }
}

function checkCommand(command: P3Command): void {
  if (!command || typeof command !== "object") refuse("Format de commande invalide.");
  const kind = Object.getOwnPropertyDescriptor(command, "kind");
  if (!kind || !("value" in kind)) refuse("Type de commande invalide.");
  const base = ["kind", "universe_id"];
  switch (command.kind) {
    case "create_anchor_with_optional_relation":
      requireFields(command, [...base, "time", "relation"]);
      checkTime(command.time);
      if (command.relation !== null) checkRelation(command.relation);
      break;
    case "create_precedence":
      requireFields(command, [...base, "relation"]);
      checkRelation(command.relation);
      break;
    case "revoke_precedence":
      requireFields(command, [...base, "precedence_id", "reason"]);
      boundedText(command.precedence_id);
      boundedText(command.reason);
      break;
    case "supersede_anchor":
      requireFields(command, [...base, "anchor_id", "time"]);
      boundedText(command.anchor_id);
      checkTime(command.time);
      break;
    default:
      refuse("commande inconnue");
  }
  boundedText(command.universe_id);
}

function checkRelation(relation: P3Relation): void {
  requireFields(relation, ["before_anchor_id", "after_anchor_id", "reason"]);
  boundedText(relation.before_anchor_id);
  boundedText(relation.after_anchor_id);
  if (!isBoundedText(relation.reason) || relation.reason.trim() === "")
    refuse("Saisissez une justification du lien de 1 à 160 caractères.");
}
/** One immutable transaction-like transition: if an edge fails, the new
 * anchor exists only in a discarded intermediate JS object.
 */
export function applyP3FictionalCommand(state: P3State, command: P3Command): P3State {
  checkCommand(command);
  const prior = verified(state, command.universe_id);
  if (state.commands_committed >= MAX_COMMANDS)
    refuse("Limite de commandes atteinte. Consultez le journal avant de réinitialiser les données fictives.");
  let draft: FictionalDraft;
  switch (command.kind) {
    case "create_anchor_with_optional_relation": {
      draft = createFictionalAnchor(prior, command.time);
      if (command.relation !== null) {
        const created = draft.snapshot.anchors[draft.snapshot.anchors.length - 1];
        const resolve = (id: string) => id === P3_NEW_ANCHOR ? created.id : id;
        const before = resolve(command.relation.before_anchor_id);
        const after = resolve(command.relation.after_anchor_id);
        if (before === after ||
            (command.relation.before_anchor_id !== P3_NEW_ANCHOR &&
             command.relation.after_anchor_id !== P3_NEW_ANCHOR))
          return refuse("la relation doit contenir exactement la nouvelle ancre");
        draft = createFictionalPrecedence(draft, before, after, command.relation.reason);
      }
      break;
    }
    case "create_precedence":
      if ([command.relation.before_anchor_id, command.relation.after_anchor_id].includes(P3_NEW_ANCHOR))
        return refuse("marqueur de nouvelle ancre interdit sans création");
      draft = createFictionalPrecedence(prior,
        command.relation.before_anchor_id, command.relation.after_anchor_id,
        command.relation.reason);
      break;
    case "revoke_precedence":
      draft = revokeFictionalPrecedence(prior, command.precedence_id, command.reason);
      break;
    case "supersede_anchor":
      // The underlying fictional reducer refuses active dependencies and
      // preserves historical source provenance when no new source is supplied.
      draft = supersedeFictionalAnchor(prior, command.anchor_id, command.time);
      break;
    default:
      return refuse("commande inconnue");
  }
  return { ...state, draft, commands_committed: state.commands_committed + 1 };
}

/** One panel, one in-memory owner. Object identity distinguishes even two
 * resets of the same universe with the same command count. No background I/O.
 * The time budget only prevents publication, it cannot interrupt JS work. */
export function createP3Session(initial: P3State, now = () => performance.now()) {
  let current = initial;
  let closed = false;
  type Reservation = { deadline: number; revoke?: () => void; requestJson?: string };
  let active: Reservation | undefined;
  let generation: SampleGeneration = { readers: new WeakMap() };
  function revokeReaders() {
    // Drop all implementations together, even if a panel retained a handle.
    generation.readers = null;
    generation = { readers: new WeakMap() };
  }
  const budgetMs = 5000;
  function reserve(expected: P3State) {
    if (expected !== current)
      return refuse("Session périmée. Vérifiez le journal avant de relancer la commande.");
    if (closed) return refuse("Session fictive fermée. Consultez le journal puis réinitialisez les données fictives pour reprendre.");
    const time = now();
    if (!Number.isFinite(time)) return refuse("Horloge indisponible. Relancez l’atelier.");
    if (active && time < active.deadline)
      return refuse("Atelier occupé. Attendez la fin de la commande puis réessayez.");
    active?.revoke?.();
    const token: Reservation = { deadline: time + budgetMs };
    active = token;
    function cancel() {
      if (active === token) active = undefined;
    }
    function check() {
      const time = now();
      if (active !== token || current !== expected)
        refuse("Commande annulée ou périmée. Vérifiez le journal avant de réessayer.");
      if (!Number.isFinite(time) || time >= token.deadline)
        refuse("Délai dépassé. La commande reste sans effet. Réessayez.");
    }
    return { check, cancel, token };
  }
  function begin(expected: P3State) {
    const { check, cancel } = reserve(expected);
    return {
      cancel,
      prepareEventPage(input: unknown): P3EventPageQuery {
        try {
          check();
          const query = eventPageQuery(expected, input);
          check();
          return query;
        } finally {
          cancel();
        }
      },
      commit(command: P3Command) {
        try {
          check();
          const next = applyP3FictionalCommand(expected, command);
          check();
          revokeReaders();
          current = next;
          return next;
        } finally {
          cancel();
        }
      },
    };
  }
  const session = {
    begin,
    createSampleReader(expected: P3State, catalog: ReadonlyMap<string, P3EventPage["events"]>) {
      if (closed || current !== expected) return refuse("Lecteur fictif périmé.");
      const owner = generation;
      const reader = createP3SampleReader(expected, catalog, raw => {
        // Also check direct or wrapped calls. Only the exact live request
        // may read rows, once. A foreign request cannot consume that right.
        const time = now();
        if (generation !== owner || !active || active.requestJson !== raw ||
            !Number.isFinite(time) || time >= active.deadline)
          return refuse("Lecture fictive refusée.");
        delete active.requestJson;
      });
      // Catalog access may have re-entered the session during construction.
      if (!owner.readers || owner !== generation) return refuse("Lecteur fictif périmé.");
      const handle = sampleHandle();
      owner.readers.set(handle, reader);
      sampleOwners.set(handle, owner);
      return handle;
    },
    requestEventPage(expected: P3State, input: unknown) {
      const { check, cancel, token } = reserve(expected);
      try {
        check();
        const query = Object.freeze(eventPageQuery(expected, input));
        check();
        if (lastPageRequest >= Number.MAX_SAFE_INTEGER)
          return refuse("Numéros de demande épuisés.");
        const request_id = ++lastPageRequest;
        // No callback, session object or generation is serialized.
        const requestJson = JSON.stringify({ request_id, query });
        const requestBytes = new TextEncoder().encode(requestJson);
        if (requestBytes.byteLength > 512)
          return refuse("Demande de page trop longue.");
        token.requestJson = requestJson;
        function deliver(value: unknown, decode?: (input: unknown) => unknown): P3EventPage {
          try {
            check();
            const decoded = decode ? decode(value) : value;
            const page = eventPageReply(expected, query, request_id, decoded);
            check();
            return page;
          } finally {
            cancel();
          }
        }
        return {
          request_id, query, requestJson, requestBytes, cancel,
          receive: (value: unknown) => deliver(value),
          receiveJson: (value: unknown) => deliver(value, decodePageJson),
          receiveBytes: (value: unknown) => deliver(value, decodePageBytes),
        };
      } catch (error) {
        cancel();
        throw error;
      }
    },
    async readEventPage(
      expected: P3State, input: unknown, reader: P3FictionalPageReader,
      panelSignal?: AbortSignal,
    ): Promise<P3EventPage> {
      if (panelSignal?.aborted) return refuse("Lecture annulée.");
      const sampleOwner = sampleOwners.get(reader);
      if (sampleOwner !== undefined && sampleOwner !== generation)
        return refuse("Lecteur fictif périmé.");
      const request = session.requestEventPage(expected, input);
      const owner = active;
      if (!owner) return refuse("Lecture annulée.");
      const controller = new AbortController();
      let timer: ReturnType<typeof setTimeout> | undefined;
      let settled = false;
      // Release only this reservation, even if an old panel goes away
      // after a reset. Never forward a caller's signal or abort reason.
      const detach = () => {
        request.cancel();
        owner.revoke?.();
      };
      // Drop the wait resources before a replacement read can start.
      // Reader abort stays in finally so its callbacks cannot re-enter
      // close or reset while the session is changing generations.
      const releaseWait = () => {
        if (!owner.revoke) return;
        delete owner.revoke;
        if (timer !== undefined) clearTimeout(timer);
        panelSignal?.removeEventListener("abort", detach);
      };
      try {
        const remaining = owner.deadline - now();
        if (!Number.isFinite(remaining) || remaining <= 0)
          return refuse("Délai de lecture dépassé.");
        // Stop waiting even when the reader ignores cancellation. A late
        // reply has no receiver and cannot cancel the next reservation.
        if (panelSignal?.aborted) return refuse("Lecture annulée.");
        const stopped = new Promise<never>((_, reject) => {
          owner.revoke = () => {
            releaseWait();
            reject(new Error("P3 fictif : Lecture annulée."));
          };
          timer = setTimeout(() => reject(new Error("P3 fictif : Délai de lecture dépassé.")),
            Math.min(remaining, budgetMs));
        });
        panelSignal?.addEventListener("abort", detach, { once: true });
        const send = async () => {
          try {
            return await reader(request.requestBytes, controller.signal);
          } catch {
            // Never expose arbitrary reader diagnostics to the panel.
            return refuse("Lecture fictive indisponible.");
          } finally {
            settled = true;
          }
        };
        return request.receiveBytes(await Promise.race([stopped, send()]));
      } finally {
        releaseWait();
        request.cancel();
        if (!settled) controller.abort();
      }
    },
    close(expected: P3State) {
      if (expected !== current)
        return refuse("Session périmée. Vérifiez le journal avant de fermer la session fictive.");
      // Revocation only: preserve the last accepted snapshot and journal.
      active?.revoke?.();
      active = undefined;
      revokeReaders();
      closed = true;
    },
    reset(snapshot: M32ChronologyProjection, revisions: readonly FictionalRevision[]) {
      const next = startP3FictionalState(snapshot, revisions);
      active?.revoke?.();
      active = undefined;
      revokeReaders();
      current = next;
      closed = false;
      return next;
    },
  };
  return session;
}
