import { EMPTY_M32_CONSULTATION_SELECTION, inspectM32Consultation } from "./M32ChronologyConsultation";
import { deriveM32Explorer } from "./M32SyntheticEventExplorer";
import type { M32ChronologyProjection } from "./M32ChronologyPreview";

/** Fictional, read-only evidence supplied explicitly; never extracted from operator data.
 * A precedence revocation is NOT an anchor withdrawal. No text parsing or inferred links. */
export type M32AnchorHistoryEvidence =
  | Readonly<{ universe_id: string; anchor_id: string; kind: "replacement"; replacement_id: string }>
  | Readonly<{ universe_id: string; anchor_id: string; kind: "withdrawal"; reason: string }>;
export type M32AnchorHistoryView =
  | Readonly<{ kind: "replacement"; lineage_ids: readonly string[]; complete: boolean }>
  | Readonly<{ kind: "withdrawal"; reason: string }>
  | Readonly<{ kind: "missing" }>;

function refuse(): never { throw new Error("Filiation fictive M3.2 refusée"); }
function validReason(value: unknown): value is string {
  return typeof value === "string" && value.trim().length > 0 && value.length <= 160 &&
    [...value].every(s => { const cp = s.codePointAt(0)!; return cp < 0xD800 || cp > 0xDFFF; });
}

/** Check the whole graph and all evidence before any filter, even hidden entries.
 * A missing historical link stays missing. Partial explicit chains are marked incomplete.
 * Complete means only that the supplied chain ends at a non-superseded anchor. */
export function inspectM32AnchorHistory(
  snapshot: M32ChronologyProjection | null,
  universeId: string,
  evidence: readonly M32AnchorHistoryEvidence[],
): ReadonlyMap<string, M32AnchorHistoryView> {
  const validated = inspectM32Consultation(snapshot, universeId, EMPTY_M32_CONSULTATION_SELECTION);
  const anchors = validated.snapshot?.anchors ?? [];
  if (!Array.isArray(evidence) || evidence.length > anchors.length) return refuse();
  const byId = new Map(anchors.map(a => [a.id, a]));
  const records = new Map<string, M32AnchorHistoryEvidence>();
  const targets = new Set<string>();
  for (const e of evidence) {
    if (!e || e.universe_id !== universeId || records.has(e.anchor_id)) return refuse();
    const a = byId.get(e.anchor_id);
    if (!a) return refuse();
    if (e.kind === "replacement") {
      if (a.status !== "superseded" || e.anchor_id === e.replacement_id ||
          !byId.has(e.replacement_id) || targets.has(e.replacement_id)) return refuse();
      targets.add(e.replacement_id);
    } else if (e.kind === "withdrawal") {
      if (a.status !== "revoked" || !validReason(e.reason)) return refuse();
    } else return refuse();
    records.set(e.anchor_id, e);
  }
  const views = new Map<string, M32AnchorHistoryView>();
  for (const a of anchors) {
    if (a.status === "current") continue;
    const record = records.get(a.id);
    if (!record) { views.set(a.id, {kind:"missing"}); continue; }
    if (record.kind === "withdrawal") {
      views.set(a.id, {kind:"withdrawal",reason:record.reason});
      continue;
    }
    const ids = [a.id];
    const seen = new Set(ids);
    let cursor = record.replacement_id;
    for (;;) {
      if (seen.has(cursor)) return refuse();
      seen.add(cursor); ids.push(cursor);
      const next = records.get(cursor);
      if (next?.kind !== "replacement") break;
      cursor = next.replacement_id;
    }
    views.set(a.id, {kind:"replacement",lineage_ids:ids,
      complete:byId.get(cursor)!.status !== "superseded"});
  }
  return views;
}

/** Compose presentation only. Original comparison and selection remain untouched. */
export function deriveM32HistoricalExplorer(
  evidence: readonly M32AnchorHistoryEvidence[],
  ...args: Parameters<typeof deriveM32Explorer>
) {
  const history = inspectM32AnchorHistory(args[0], args[1], evidence);
  const view = deriveM32Explorer(...args);
  return {...view, rows:view.rows.map(row => ({...row, anchor_history:history.get(row.id) ?? null}))};
}
