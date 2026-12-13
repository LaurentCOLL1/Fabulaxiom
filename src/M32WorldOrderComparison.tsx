import type { ReactElement } from "react";
import {
  decodeM32ChronologyProjection, compareM32IdentityScalars,
  M32ActivePrecedenceConflict,
  type M32ChronologyProjection,
  type M32PrecedenceProjection,
} from "./M32ChronologyPreview";

/**
 * M3.2 synthetic-only, unmounted world-time pair inspection.
 * No Tauri command, live DB, user identity, filesystem, network or write.
 * A human-authored active precedence graph is NOT a global time axis.
 */
export type M32WorldRelation = "same" | "before" | "after" | "incomparable";
export type M32WitnessStep = Readonly<{
  precedence_id: string;
  before_anchor_id: string;
  after_anchor_id: string;
  human_reason: string;
}>;
export type M32WorldComparison = Readonly<{
  left_anchor_id: string;
  right_anchor_id: string;
  relation: M32WorldRelation;
  witness: readonly M32WitnessStep[];
  witness_selection_policy: "shortest_active_chain_then_edge_id";
  data_origin: "synthetic_in_memory_only";
  edit_controls_available: false;
}>;

function nonblank(v: unknown): v is string {
  return typeof v === "string" && v.trim().length > 0;
}
// JS .length counts UTF-16 units; the Stage 25 Python limit counts Unicode
// code points. Short-circuit beyond 256 without materializing a long array.
function validSelectedId(value: unknown): value is string {
  if (!nonblank(value)) return false;
  let count = 0;
  for (let offset = 0; offset < value.length;) {
    const codePoint = value.codePointAt(offset);
    if (codePoint !== undefined && codePoint >= 0xD800 && codePoint <= 0xDFFF)
      return false;
    offset += codePoint !== undefined && codePoint > 0xFFFF ? 2 : 1;
    if (++count > 256) return false;
  }
  return true;
}
function refused(message: string): never {
  throw new Error("Comparaison M3.2 refusée : " + message);
}
function witnessStep(edge: M32PrecedenceProjection): M32WitnessStep {
  return {
    precedence_id: edge.id,
    before_anchor_id: edge.before_anchor_id,
    after_anchor_id: edge.after_anchor_id,
    human_reason: edge.reason,
  };
}

// Portable Unicode-scalar ID order, never locale-dependent ICU collation.
// Only a synthetic illustrative witness; no Python Stage25/26 parity claimed.
function findWitness(
  adjacency: ReadonlyMap<string, readonly M32PrecedenceProjection[]>,
  start: string,
  goal: string,
): readonly M32WitnessStep[] | null {
  const visited = new Set<string>([start]);
  const pending: { id: string; witness: readonly M32WitnessStep[] }[] = [
    { id: start, witness: [] },
  ];
  for (let i = 0; i < pending.length; i += 1) {
    const item = pending[i];
    for (const edge of adjacency.get(item.id) ?? []) {
      if (visited.has(edge.after_anchor_id)) continue;
      const path = [...item.witness, witnessStep(edge)];
      if (edge.after_anchor_id === goal) return path;
      visited.add(edge.after_anchor_id);
      pending.push({ id: edge.after_anchor_id, witness: path });
    }
  }
  return null;
}

export function compareM32WorldOrder(
  snapshot: M32ChronologyProjection,
  expectedUniverseId: string,
  leftAnchorId: string,
  rightAnchorId: string,
): M32WorldComparison {
  const graph = activeGraph(snapshot, expectedUniverseId, [leftAnchorId, rightAnchorId]);
  return compareInGraph(graph, leftAnchorId, rightAnchorId);
}

type ActiveGraph = ReadonlyMap<string, readonly M32PrecedenceProjection[]>;

function activeGraph(
  snapshot: M32ChronologyProjection,
  expectedUniverseId: string,
  selection: readonly string[],
): ActiveGraph {
  const checked = decodeM32ChronologyProjection(snapshot, expectedUniverseId);
  // Match the historical Stage 25 selection contract on toy data.
  // This is only a bound on selected IDs, never a permission to inspect
  // live source records or infer a chronology from identifier text.
  if (!selection.every(validSelectedId)) {
    return refused("identifiants explicites de 256 caractères maximum requis");
  }
  const byId = new Map(checked.anchors.map(anchor => [anchor.id, anchor]));
  if (selection.some(id => byId.get(id)?.status !== "current")) {
    return refused("identifiant étranger, absent ou historique");
  }

  const activeEdges = checked.precedences.filter(edge => edge.status === "current");
  const endpointPairs = new Set<string>();
  const adjacency = new Map<string, M32PrecedenceProjection[]>();
  const degrees = new Map<string, number>();
  for (const anchor of checked.anchors) {
    if (anchor.status === "current") {
      adjacency.set(anchor.id, []);
      degrees.set(anchor.id, 0);
    }
  }

  for (const edge of activeEdges) {
    if (!adjacency.has(edge.before_anchor_id) || !adjacency.has(edge.after_anchor_id)) {
      return refused("relation active vers une assertion historique");
    }
    // Pair serialization is internal to the toy and cannot confuse e.g. a:b / ab:c.
    const pair = JSON.stringify([edge.before_anchor_id, edge.after_anchor_id]);
    if (endpointPairs.has(pair)) return refused("relation active doublonnée");
    endpointPairs.add(pair);
    adjacency.get(edge.before_anchor_id)!.push(edge);
    degrees.set(edge.after_anchor_id, degrees.get(edge.after_anchor_id)! + 1);
  }
  for (const outgoing of adjacency.values()) {
    outgoing.sort((a, b) => compareM32IdentityScalars(a.id, b.id));
  }

  // Fail closed on a cycle anywhere in the current graph, even if the
  // selected endpoints are not directly involved.
  const zeroDegree = [...degrees.keys()].filter(id => degrees.get(id) === 0);
  let traversed = 0;
  for (let i = 0; i < zeroDegree.length; i += 1) {
    const current = zeroDegree[i];
    traversed += 1;
    for (const edge of adjacency.get(current) ?? []) {
      const newDegree = degrees.get(edge.after_anchor_id)! - 1;
      degrees.set(edge.after_anchor_id, newDegree);
      if (newDegree === 0) zeroDegree.push(edge.after_anchor_id);
    }
  }
  if (traversed !== degrees.size) return refused("cycle de précédence active");

  return adjacency;
}

function compareInGraph(
  adjacency: ActiveGraph,
  leftAnchorId: string,
  rightAnchorId: string,
): M32WorldComparison {
  if (leftAnchorId === rightAnchorId) {
    return {
      left_anchor_id: leftAnchorId, right_anchor_id: rightAnchorId,
      relation: "same", witness: [],
      witness_selection_policy: "shortest_active_chain_then_edge_id",
      data_origin: "synthetic_in_memory_only",
      edit_controls_available: false,
    };
  }
  const forward = findWitness(adjacency, leftAnchorId, rightAnchorId);
  const reverse = forward ? null : findWitness(adjacency, rightAnchorId, leftAnchorId);
  return {
    left_anchor_id: leftAnchorId,
    right_anchor_id: rightAnchorId,
    relation: forward ? "before" : reverse ? "after" : "incomparable",
    witness: forward ?? reverse ?? [],
    witness_selection_policy: "shortest_active_chain_then_edge_id",
    data_origin: "synthetic_in_memory_only",
    edit_controls_available: false,
  };
}

/** Only explicit active anchors constrain this strict interval. Free text is opaque. */
export function inspectM32StrictWindow(
  snapshot: M32ChronologyProjection,
  expectedUniverseId: string,
  lowerAnchorId: string,
  eventAnchorId: string,
  upperAnchorId: string,
) {
  const graph = activeGraph(snapshot, expectedUniverseId,
    [lowerAnchorId, eventAnchorId, upperAnchorId]);
  const start = compareInGraph(graph, lowerAnchorId, eventAnchorId);
  const end = compareInGraph(graph, eventAnchorId, upperAnchorId);
  if (start.relation === "before" && end.relation === "before") {
    return { status: "confirmed" } as const;
  }
  // The bounds themselves may be reversed even when the event is disconnected.
  const bounds = compareInGraph(graph, lowerAnchorId, upperAnchorId);
  const conflict = [start, end, bounds]
    .filter(pair => pair.relation === "same" || pair.relation === "after")
    .sort((a, b) => a.witness.length - b.witness.length)[0];
  return conflict
    ? { status: "impossible", conflict } as const
    : { status: "indeterminate" } as const;
}

function WitnessList({ steps }: { steps: readonly M32WitnessStep[] }): ReactElement {
  return <ol>{steps.map(step => <li key={step.precedence_id}>
    <code>{step.before_anchor_id}</code> avant <code>{step.after_anchor_id}</code>
    {" — "}<code>{step.precedence_id}</code>
    {" — motif : "}{step.human_reason}
  </li>)}</ol>;
}

function GraphConflictDetails({ conflict }: { conflict: M32ActivePrecedenceConflict }): ReactElement {
  const reason = {
    self_link: "Une relation active relie une ancre à elle-même.",
    duplicate_pair: "Deux relations actives relient les mêmes ancres dans le même sens.",
    cycle: "Les relations actives suivantes forment un cycle.",
  }[conflict.kind];
  return <>
    <p>{reason}</p>
    <ol aria-label="Relations actives en conflit">{conflict.relations.map(edge => <li key={edge.id}>
      <code>{edge.before_anchor_id}</code> avant <code>{edge.after_anchor_id}</code>
      {" — "}<code>{edge.id}</code>
    </li>)}</ol>
  </>;
}

export function M32StrictWindowPreview({
  snapshot, expectedUniverseId, lowerAnchorId, eventAnchorId, upperAnchorId,
}: {
  snapshot: M32ChronologyProjection;
  expectedUniverseId: string;
  lowerAnchorId: string;
  eventAnchorId: string;
  upperAnchorId: string;
}): ReactElement {
  let result: ReturnType<typeof inspectM32StrictWindow>;
  try {
    result = inspectM32StrictWindow(
      snapshot, expectedUniverseId, lowerAnchorId, eventAnchorId, upperAnchorId,
    );
  } catch (error) {
    if (error instanceof M32ActivePrecedenceConflict) {
      return <section role="alert" aria-label="Vérification d’intervalle refusée">
        <h2>Vérification refusée</h2>
        <GraphConflictDetails conflict={error} />
      </section>;
    }
    return <p role="alert">Vérification refusée. Vérifiez l’univers, les ancres et les relations actives.</p>;
  }
  return <section aria-label="Intervalle fictif en lecture seule">
    <h2>Intervalle strict demandé</h2>
    <p><code>{lowerAnchorId}</code> avant <code>{eventAnchorId}</code> avant <code>{upperAnchorId}</code></p>
    {result.status === "impossible" ? <>
      <p role="status">Intervalle strict impossible</p>
      {result.conflict.relation === "same"
        ? <p>La même ancre <code>{result.conflict.left_anchor_id}</code> occupe deux positions.</p>
        : <WitnessList steps={result.conflict.witness} />}
    </> : <p role="status">{result.status === "confirmed"
      ? "Intervalle confirmé par les relations actives."
      : "Ordre indéterminé. Les relations actives ne suffisent pas."}</p>}
  </section>;
}

const descriptions: Record<M32WorldRelation, string> = {
  same: "Même assertion : identité exacte, sans relation inventée",
  before: "Avant : précédence humaine explicite ou transitive",
  after: "Après : précédence humaine explicite ou transitive",
  incomparable: "Ordre indéterminé : aucune précédence humaine ne relie ces assertions",
};

/** Unmounted React preview. No text inference and no editing controls. */
export default function M32WorldOrderComparison({
  expectedUniverseId, snapshot, leftAnchorId, rightAnchorId,
}: {
  expectedUniverseId: string;
  snapshot: M32ChronologyProjection | null;
  leftAnchorId: string;
  rightAnchorId: string;
}): ReactElement {
  if (!snapshot) {
    return <section role="status" aria-label="Comparaison M3.2 isolée">
      <h2>Comparaison chronologique — aucune donnée synthétique fournie</h2>
    </section>;
  }
  let value: M32WorldComparison;
  try {
    value = compareM32WorldOrder(
      snapshot, expectedUniverseId, leftAnchorId, rightAnchorId,
    );
  } catch (error) {
    return <section role="alert" aria-label="Comparaison M3.2 refusée">
      <h2>Comparaison refusée</h2>
      {error instanceof M32ActivePrecedenceConflict
        ? <GraphConflictDetails conflict={error} />
        : <p>Univers, sources ou précédences non qualifiés. Aucune conclusion affichée.</p>}
    </section>;
  }
  return <section aria-label="Comparaison M3.2 isolée">
    <h2>Comparaison de chronologie fictive — lecture seule</h2>
    <p>Univers : <code>{expectedUniverseId}</code></p>
    <p>Deux assertions explicitement sélectionnées :
      {" "}<code>{value.left_anchor_id}</code> / <code>{value.right_anchor_id}</code>
    </p>
    <p role="status">{descriptions[value.relation]}</p>
    <p>Les éventuelles chaînes justificatives sont minimales ; à longueur égale,
      une chaîne est choisie par identifiants de relations, pas par ordre de saisie.
      Ce témoin est illustratif et non une chronologie totale.</p>
    {value.witness.length ? <section aria-label="Justification des précédences">
      <h3>Relations humaines justificatives</h3>
      <WitnessList steps={value.witness} />
    </section> : <p>Aucune chaîne de précédences n’est inventée.</p>}
    <p>La liste n’établit aucun ordre total ni calendrier grégorien.</p>
    <p>Les anciennes assertions sont consultables ailleurs mais ne servent pas
      de preuve d’ordre courant. Aucune modification ni commande IPC disponible.</p>
  </section>;
}
