import type { ReactElement } from "react";

/**
 * M3.2 standalone synthetic read-only preview, NOT mounted by App.tsx.
 * Only invented fixture data; NO operator data, Tauri IPC or editing.
 * A sorted identity list is NOT interpreted as historical chronology.
 */
export type M32TimeKind = "exact" | "approximate" | "relative" | "unknown";
export type M32AssertionStatus = "current" | "revoked" | "superseded";

export type M32AnchorProjection = {
  id: string;
  universe_id: string;
  time_kind: M32TimeKind;
  status: M32AssertionStatus;
  calendar_name: string | null;
  // Explicit invented identity only, never derived from a display name.
  calendar_id?: string | null;
  fictional_label: string | null;
  precision_text: string | null;
  // Optional invented textual bounds; never parsed as dates or inferred from precision.
  window_start_text?: string | null;
  window_end_text?: string | null;
  source_revision_id: string | null;
};

export type M32PrecedenceProjection = {
  id: string;
  universe_id: string;
  before_anchor_id: string;
  after_anchor_id: string;
  status: M32AssertionStatus;
  reason: string;
};

export type M32SceneNarration = {
  scene_id: string;
  universe_id: string;
  novel_id: string;
  novel_title: string;
  chapter_id: string;
  chapter_title: string;
  chapter_order: number;
  scene_order: number;
  scene_title: string;
};

export type M32ChronologyProjection = {
  universe_id: string;
  anchors: M32AnchorProjection[];
  precedences: M32PrecedenceProjection[];
  narration: M32SceneNarration[];
  reader_reveal_status: "not_authored";
};

const kinds: Record<M32TimeKind, string> = {
  exact: "Date fictive exacte",
  approximate: "Période approximative",
  relative: "Position relative",
  unknown: "Date inconnue",
};

const statuses: Record<M32AssertionStatus, string> = {
  current: "En vigueur",
  revoked: "Révoquée (historique)",
  superseded: "Remplacée (historique)",
};

// Fiction-only projection identities must be Unicode scalar strings. A UTF-16
// surrogate without its counterpart is never an authored event identity.
// This source-only rule does NOT establish operator or Stage25/26 parity.
/** Stable Unicode scalar identity ordering for fictional, prevalidated IDs.
 * No locale collation or inferred world chronology. No Unicode normalization.
 */
export function compareM32IdentityScalars(a: string, b: string): number {
  const left = a[Symbol.iterator]();
  const right = b[Symbol.iterator]();
  for (;;) {
    const x = left.next();
    const y = right.next();
    if (x.done || y.done) return x.done === y.done ? 0 : x.done ? -1 : 1;
    const ac = x.value.codePointAt(0)!;
    const bc = y.value.codePointAt(0)!;
    if (ac !== bc) return ac < bc ? -1 : 1;
  }
}

function wellFormedM32Identity(value: string): boolean {
  for (let i = 0; i < value.length;) {
    const scalar = value.codePointAt(i)!;
    if (scalar >= 0xD800 && scalar <= 0xDFFF) return false;
    i += scalar > 0xFFFF ? 2 : 1;
  }
  return true;
}
function wellFormedM32ProjectionIdentities(value: M32ChronologyProjection): boolean {
  return wellFormedM32Identity(value.universe_id) &&
    value.anchors.every(a => wellFormedM32Identity(a.id) &&
      (a.source_revision_id === null || wellFormedM32Identity(a.source_revision_id))) &&
    value.precedences.every(e => wellFormedM32Identity(e.id) &&
      wellFormedM32Identity(e.before_anchor_id) &&
      wellFormedM32Identity(e.after_anchor_id)) &&
    value.narration.every(s => wellFormedM32Identity(s.scene_id) &&
      wellFormedM32Identity(s.novel_id) &&
      wellFormedM32Identity(s.chapter_id));
}

function validNonblank(value: unknown): value is string {
  return typeof value === "string" && value.trim().length > 0;
}
function validWindowText(value: unknown): boolean {
  return value === undefined || value === null ||
    (validNonblank(value) && value.length <= 512 && wellFormedM32Identity(value));
}
function isKind(value: unknown): value is M32TimeKind {
  return typeof value === "string" && Object.prototype.hasOwnProperty.call(kinds, value);
}
function isStatus(value: unknown): value is M32AssertionStatus {
  return typeof value === "string" && Object.prototype.hasOwnProperty.call(statuses, value);
}

type ActiveConflictKind = "self_link" | "duplicate_pair" | "cycle";
type ConflictRelation = Readonly<Pick<M32PrecedenceProjection,
  "id" | "before_anchor_id" | "after_anchor_id">>;

export class M32ActivePrecedenceConflict extends Error {
  readonly relations: readonly ConflictRelation[];

  constructor(readonly kind: ActiveConflictKind, edges: readonly M32PrecedenceProjection[]) {
    const message = {
      self_link: "relation invalide : auto-lien actif",
      duplicate_pair: "précédence active doublonnée",
      cycle: "cycle actif de précédences humaines",
    }[kind];
    super("Projection M3.2 : " + message);
    this.relations = edges.map(({ id, before_anchor_id, after_anchor_id }) =>
      ({ id, before_anchor_id, after_anchor_id }));
  }
}

function activeCycleWitness(
  edges: readonly M32PrecedenceProjection[],
  remaining: ReadonlyMap<string, number>,
): readonly M32PrecedenceProjection[] {
  const predecessors = new Map<string, M32PrecedenceProjection>();
  for (const edge of edges) {
    if (edge.status !== "current" || !remaining.get(edge.before_anchor_id) ||
        !remaining.get(edge.after_anchor_id)) continue;
    const previous = predecessors.get(edge.after_anchor_id);
    if (!previous || compareM32IdentityScalars(edge.id, previous.id) < 0) {
      predecessors.set(edge.after_anchor_id, edge);
    }
  }
  // Every remaining node has an incoming edge from the remaining graph.
  // Walk backwards to a repeat and discard any tail outside the cycle.
  const path: M32PrecedenceProjection[] = [];
  const seen = new Map<string, number>();
  let node = [...predecessors.keys()].sort(compareM32IdentityScalars)[0];
  while (!seen.has(node)) {
    const edge = predecessors.get(node);
    if (!edge) return [];
    seen.set(node, path.length);
    path.push(edge);
    node = edge.before_anchor_id;
  }
  return path.slice(seen.get(node)).reverse();
}

// Validate boundaries even for candidate read-only data. Never reveal an
// unverified mixed-Universe projection or silently promote old assertions.
export function decodeM32ChronologyProjection(
  input: M32ChronologyProjection,
  expectedUniverseId: string,
): M32ChronologyProjection {
  if (!validNonblank(expectedUniverseId) ||
      input?.universe_id !== expectedUniverseId ||
      !Array.isArray(input.anchors) ||
      !Array.isArray(input.precedences) ||
      !Array.isArray(input.narration) ||
      input.reader_reveal_status !== "not_authored") {
    throw new Error("Projection M3.2 : Univers ou structure invalide");
  }
  if (input.anchors.length > 512 || input.precedences.length > 2048 ||
      input.narration.length > 2048) {
    throw new Error("Projection M3.2 : volume synthétique excessif");
  }
  // Apply before ANY rendering, including all-history and zero-current views.
  if (!wellFormedM32Identity(expectedUniverseId) ||
      !wellFormedM32ProjectionIdentities(input)) {
    throw new Error("Projection M3.2 : identifiant Unicode non scalaire");
  }
  const ids = new Set<string>();
  const anchorStatuses = new Map<string, M32AssertionStatus>();
  for (const a of input.anchors) {
    if (a.universe_id !== expectedUniverseId || !validNonblank(a.id) ||
        ids.has(a.id) || !isKind(a.time_kind) ||
        !isStatus(a.status) ||
        (a.time_kind === "exact" &&
          (!validNonblank(a.fictional_label) || !validNonblank(a.calendar_name))) ||
        (a.time_kind === "approximate" &&
          (!validNonblank(a.precision_text) || !validNonblank(a.calendar_name))) ||
        ((a.time_kind === "unknown" || a.time_kind === "relative") &&
          (a.fictional_label !== null || a.calendar_name !== null ||
           a.precision_text !== null)) ||
        (a.calendar_id != null &&
          (!validNonblank(a.calendar_id) || a.calendar_id.length > 256 ||
           !wellFormedM32Identity(a.calendar_id) ||
           (a.time_kind !== "exact" && a.time_kind !== "approximate"))) ||
        !validWindowText(a.window_start_text) || !validWindowText(a.window_end_text) ||
        (a.time_kind !== "approximate" &&
          (a.window_start_text != null || a.window_end_text != null)) ||
        (a.window_end_text != null && a.window_start_text == null) ||
        (a.source_revision_id !== null && !validNonblank(a.source_revision_id))) {
      throw new Error("Projection M3.2 : ancre invalide ou étrangère");
    }
    ids.add(a.id);
    anchorStatuses.set(a.id, a.status);
  }
  const edgeIds = new Set<string>();
  const activePairs = new Map<string, Map<string, M32PrecedenceProjection>>();
  let conflict: M32ActivePrecedenceConflict | undefined;
  for (const edge of input.precedences) {
    if (edge.universe_id !== expectedUniverseId ||
        !validNonblank(edge.id) || edgeIds.has(edge.id) ||
        !ids.has(edge.before_anchor_id) || !ids.has(edge.after_anchor_id) ||
        (edge.before_anchor_id === edge.after_anchor_id && edge.status !== "current") ||
        !isStatus(edge.status) || !validNonblank(edge.reason)) {
      throw new Error("Projection M3.2 : relation invalide ou étrangère");
    }
    edgeIds.add(edge.id);
    if (edge.status === "current") {
      // A present-tense assertion cannot use a retired historical anchor.
      if (anchorStatuses.get(edge.before_anchor_id) !== "current" ||
          anchorStatuses.get(edge.after_anchor_id) !== "current") {
        throw new Error("Projection M3.2 : précédence active sur ancre historique");
      }
      // Different assertion IDs must not disguise the same live relationship.
      const targets = activePairs.get(edge.before_anchor_id) ?? new Map<string, M32PrecedenceProjection>();
      const previous = targets.get(edge.after_anchor_id);
      if (edge.before_anchor_id === edge.after_anchor_id) {
        conflict ??= new M32ActivePrecedenceConflict("self_link", [edge]);
      } else if (previous) {
        conflict ??= new M32ActivePrecedenceConflict("duplicate_pair", [previous, edge]);
      }
      if (!previous) targets.set(edge.after_anchor_id, edge);
      activePairs.set(edge.before_anchor_id, targets);
    }
  }
  // A projection must not present a cycle of currently asserted human
  // precedences as a valid world chronology. Historical/revoked assertions
  // remain visible but do not participate in the active graph.
  const incoming = new Map<string, number>([...ids].map(id => [id, 0]));
  const outgoing = new Map<string, string[]>();
  for (const edge of input.precedences) {
    if (edge.status !== "current") continue;
    incoming.set(edge.after_anchor_id, (incoming.get(edge.after_anchor_id) ?? 0) + 1);
    const successors = outgoing.get(edge.before_anchor_id) ?? [];
    successors.push(edge.after_anchor_id);
    outgoing.set(edge.before_anchor_id, successors);
  }
  const pending = [...incoming].filter(([, count]) => count === 0)
    .map(([id]) => id);
  let visited = 0;
  for (let i = 0; i < pending.length; i += 1) {
    const id = pending[i];
    visited += 1;
    for (const next of outgoing.get(id) ?? []) {
      const remaining = (incoming.get(next) ?? 0) - 1;
      incoming.set(next, remaining);
      if (remaining === 0) pending.push(next);
    }
  }
  if (visited !== ids.size) {
    conflict ??= new M32ActivePrecedenceConflict("cycle", activeCycleWitness(input.precedences, incoming));
  }
  const scenes = new Set<string>();
  for (const scene of input.narration) {
    if (scene.universe_id !== expectedUniverseId ||
        !validNonblank(scene.scene_id) || scenes.has(scene.scene_id) ||
        !validNonblank(scene.novel_id) || !validNonblank(scene.novel_title) ||
        !validNonblank(scene.chapter_id) || !validNonblank(scene.chapter_title) ||
        !validNonblank(scene.scene_title) ||
        !Number.isSafeInteger(scene.chapter_order) || scene.chapter_order < 0 ||
        !Number.isSafeInteger(scene.scene_order) || scene.scene_order < 0) {
      throw new Error("Projection M3.2 : scène de narration invalide");
    }
    scenes.add(scene.scene_id);
  }
  // Report only after ruling out malformed or mixed-Universe data.
  if (conflict) throw conflict;
  return input;
}

export default function M32ChronologyPreview({
  expectedUniverseId,
  snapshot,
}: {
  expectedUniverseId: string;
  snapshot: M32ChronologyProjection | null;
}): ReactElement {
  if (!snapshot) {
    return (
      <section aria-label="Chronologie M3.2 isolée" role="status">
        <h2>Chronologie manuelle — aucune donnée vérifiée</h2>
        <p>Aucune commande IPC de modification n’est disponible dans cette projection.</p>
      </section>
    );
  }
  let checked: M32ChronologyProjection;
  try {
    checked = decodeM32ChronologyProjection(snapshot, expectedUniverseId);
  } catch {
    return (
      <section role="alert" aria-label="Projection M3.2 refusée">
        <h2>Projection de chronologie refusée</h2>
        <p>Univers, références ou états incohérents. Aucune donnée n’est affichée.</p>
      </section>
    );
  }
  const anchors = [...checked.anchors].sort((a, b) => compareM32IdentityScalars(a.id, b.id));
  const precedences = [...checked.precedences].sort((a, b) => compareM32IdentityScalars(a.id, b.id));
  // Keep manuscript ordering *inside a novel*; cross-novel ordering is unknown.
  const narration = [...checked.narration].sort((a, b) =>
    compareM32IdentityScalars(a.novel_id, b.novel_id) ||
    a.chapter_order - b.chapter_order ||
    a.scene_order - b.scene_order ||
    compareM32IdentityScalars(a.scene_id, b.scene_id),
  );
  return (
    <section aria-label="Chronologie M3.2 isolée">
      <h2>Chronologie manuelle — projection en lecture seule</h2>
      <p>Univers : <code>{checked.universe_id}</code></p>
      <p>Les identifiants sont triés pour l’affichage seulement, sans inventer une chronologie.</p>
      <section aria-label="Chronologie du monde">
        <h3>Chronologie du monde</h3>
        {anchors.length === 0 ? <p>Aucune ancre temporelle déclarée.</p> : (
          <ul>{anchors.map((anchor) => (
            <li key={anchor.id}>
              <strong>{anchor.id}</strong> — {kinds[anchor.time_kind]} — {statuses[anchor.status]}
              {anchor.fictional_label && <span> — {anchor.fictional_label}</span>}
              {anchor.calendar_name && <span> ({anchor.calendar_name})</span>}
              {anchor.calendar_id != null && <span> — ID fictif : <code>{anchor.calendar_id}</code></span>}
              {anchor.window_start_text != null && <span> — début déclaré : {anchor.window_start_text}</span>}
              {anchor.window_end_text != null && <span> — fin déclarée : {anchor.window_end_text}</span>}
              {anchor.precision_text && <span> — précision : {anchor.precision_text}</span>}
              {anchor.source_revision_id && <span> — révision : {anchor.source_revision_id}</span>}
            </li>
          ))}</ul>
        )}
        <h4>Avant / après — assertions humaines</h4>
        {precedences.length === 0 ? <p>Aucune relation explicitement déclarée.</p> : (
          <ul>{precedences.map((edge) => (
            <li key={edge.id}>
              <strong>{edge.before_anchor_id}</strong> avant <strong>{edge.after_anchor_id}</strong>
              {" — "}{statuses[edge.status]} — motif : {edge.reason}
            </li>
          ))}</ul>
        )}
      </section>
      <section aria-label="Ordre de narration">
        <h3>Ordre de narration</h3>
        <p>Ordre par roman, chapitre et scène. Aucun ordre global entre romans n’est déduit.</p>
        {narration.length === 0 ? <p>Aucune scène liée au manuscrit.</p> : (
          <ol>{narration.map((scene) => (
            <li key={scene.scene_id}>
              {scene.novel_title} / {scene.chapter_title} / {scene.scene_title}
              {" — "}position : {scene.chapter_order + 1}.{scene.scene_order + 1}
            </li>
          ))}</ol>
        )}
      </section>
      <section aria-label="Ordre de révélation au lecteur">
        <h3>Ordre de révélation au lecteur</h3>
        <p>Non renseigné : aucune révélation ne peut être inférée du texte, des scènes ou du temps du monde.</p>
      </section>
      <p>Prototype sans commandes IPC, sans sauvegarde et sans modification de SQLite.</p>
    </section>
  );
}
