import type { M32ChronologyProjection } from "./M32ChronologyPreview";
import { compareM32WorldOrder, type M32WorldComparison } from "./M32WorldOrderComparison";

/** Unmounted fictional comparison batch, not a persisted command or a source authority. */
export type M32ExplicitPair = Readonly<{ left_anchor_id: string; right_anchor_id: string }>;
export const M32_BATCH_LIMIT = 16;
export type M32BatchGroup = Readonly<{ pair: readonly [string, string]; indices: readonly number[] }>;
export type M32Batch = Readonly<{
  comparisons: readonly M32WorldComparison[];
  groups: readonly M32BatchGroup[];
  data_origin: "synthetic_in_memory_only";
  edit_controls_available: false;
}>;

function refuse(reason: string): never {
  throw new Error("Lot M3.2 refusé : " + reason);
}

export function compareM32FictionalBatch(
  snapshot: M32ChronologyProjection, universe: string, requested: unknown,
): M32Batch {
  if (!Array.isArray(requested) || requested.length < 1 || requested.length > M32_BATCH_LIMIT)
    return refuse("1 à 16 paires explicites requises");
  const comparisons: M32WorldComparison[] = [];
  const groups = new Map<string, {pair: [string, string]; indices: number[]}>();
  for (let i = 0; i < requested.length; i++) {
    if (!Object.prototype.hasOwnProperty.call(requested, i)) return refuse("lot lacunaire");
    const item: unknown = requested[i];
    if (item === null || typeof item !== "object" || Array.isArray(item)) return refuse("paire invalide");
    const pair = item as Record<string, unknown>;
    const keys = Reflect.ownKeys(pair);
    if (keys.length !== 2 || !Object.prototype.hasOwnProperty.call(pair, "left_anchor_id")
        || !Object.prototype.hasOwnProperty.call(pair, "right_anchor_id")
        || typeof pair.left_anchor_id !== "string" || typeof pair.right_anchor_id !== "string")
      return refuse("deux identifiants explicites requis");
    // All requests use the established fail-closed modern graph/identity checks.
    // No result leaves this function if any single comparison refuses.
    const value = compareM32WorldOrder(snapshot, universe, pair.left_anchor_id, pair.right_anchor_id);
    comparisons.push(value);
    const left = value.left_anchor_id, right = value.right_anchor_id;
    // Canonical key only for grouping identical unordered pairs, never chronology.
    const canonical: [string, string] = left <= right ? [left, right] : [right, left];
    const key = JSON.stringify(canonical);
    const group = groups.get(key);
    if (group) group.indices.push(i);
    else groups.set(key, {pair: canonical, indices: [i]});
  }
  return {comparisons, groups: [...groups.values()], data_origin: "synthetic_in_memory_only",
    edit_controls_available: false};
}

/** Recompute from explicit input, not a caller-supplied result or authority token. */
export function projectM32FictionalBatchHandoff(
  snapshot: M32ChronologyProjection, universe: string, requested: unknown,
) {
  const batch = compareM32FictionalBatch(snapshot, universe, requested);
  return {
    universe_id: universe,
    pairs: batch.comparisons.map(value => ({
      left_anchor_id: value.left_anchor_id, right_anchor_id: value.right_anchor_id,
      relation: value.relation,
      witness_precedence_ids: value.witness.map(step => step.precedence_id),
    })),
    groups: batch.groups,
    data_origin: "synthetic_in_memory_only" as const,
    edit_controls_available: false as const,
  };
}
