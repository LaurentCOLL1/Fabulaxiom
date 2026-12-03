import { deriveM32Explorer } from "./M32SyntheticEventExplorer";
import { inspectM32AnchorHistory, type M32AnchorHistoryEvidence } from "./m32AnchorHistoryInspection";
export * from "./m32AnchorHistoryInspection";

/** Compose presentation only. Original comparison and selection remain untouched. */
export function deriveM32HistoricalExplorer(
  evidence: readonly M32AnchorHistoryEvidence[],
  ...args: Parameters<typeof deriveM32Explorer>
) {
  const history = inspectM32AnchorHistory(args[0], args[1], evidence);
  const view = deriveM32Explorer(...args);
  return {...view, rows:view.rows.map(row => ({...row, anchor_history:history.get(row.id) ?? null}))};
}
