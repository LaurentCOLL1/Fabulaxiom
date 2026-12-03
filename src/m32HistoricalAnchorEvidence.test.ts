import { describe, expect, it } from "vitest";
import type { M32ChronologyProjection, M32AssertionStatus } from "./M32ChronologyPreview";
import { deriveM32HistoricalExplorer, inspectM32AnchorHistory, type M32AnchorHistoryEvidence } from "./m32HistoricalAnchorEvidence";
import { deriveM32Explorer } from "./M32SyntheticEventExplorer";

const universe = "fiction-stage24-history";
const selection = {leftAnchorId:"new",rightAnchorId:"other"};
function fixture(): M32ChronologyProjection {
  const anchor = (id: string, status: M32AssertionStatus) => ({
    id, universe_id:universe, status, time_kind:"unknown" as const, calendar_name:null,
    fictional_label:null, precision_text:null, source_revision_id:null,
  });
  return {universe_id:universe, reader_reveal_status:"not_authored", narration:[],
    anchors:[anchor("new","current"),anchor("old","superseded"),anchor("mid","superseded"),
      anchor("withdraw","revoked"),anchor("unknown-withdraw","revoked"),anchor("other","current")],
    precedences:[{id:"edge",universe_id:universe,before_anchor_id:"new",after_anchor_id:"other",status:"current",reason:"fictional edge"}]};
}
const link = (a: string,b: string): M32AnchorHistoryEvidence =>
  ({kind:"replacement",universe_id:universe,anchor_id:a,replacement_id:b});
const withdrawal: M32AnchorHistoryEvidence =
  {kind:"withdrawal",universe_id:universe,anchor_id:"withdraw",reason:"  retired <fiction>  "};
const evidence = [link("old","mid"),link("mid","new"),withdrawal];
describe("Stage24 explicit fictional anchor history",()=>{
  it("shows only explicitly supplied lineage on replaced rows",()=>{
    const v=deriveM32HistoricalExplorer(evidence,fixture(),universe,selection,"","superseded",0);
    expect(v.rows.map(r=>r.id)).toEqual(["mid","old"]);
    expect(v.rows[1].anchor_history).toEqual({kind:"replacement",lineage_ids:["old","mid","new"],complete:true});
  });
  it("keeps exact withdrawal reason distinct from missing evidence",()=>{
    const v=deriveM32HistoricalExplorer(evidence,fixture(),universe,selection,"","revoked",0);
    expect(v.rows.map(r=>[r.id,r.anchor_history])).toEqual([
      ["unknown-withdraw",{kind:"missing"}],["withdraw",{kind:"withdrawal",reason:"  retired <fiction>  "}]]);
  });
  it("does not infer a missing link from status or nearby IDs",()=>{
    const v=inspectM32AnchorHistory(fixture(),universe,[link("old","mid")]);
    expect(v.get("old")).toEqual({kind:"replacement",lineage_ids:["old","mid"],complete:false});
    expect(v.get("mid")).toEqual({kind:"missing"});
    expect(v.get("new")).toBeUndefined();
  });
  it("refuses self links cycles duplicate sources and merged chains even when hidden",()=>{
    for(const entries of [[link("old","old")],[link("old","mid"),link("mid","old")],
      [link("old","mid"),link("old","new")],[link("old","new"),link("mid","new")]]) {
      expect(()=>deriveM32HistoricalExplorer(entries,fixture(),universe,selection,"","current",0)).toThrow();
    }
  });
  it("refuses unknown foreign or incompatible anchor evidence",()=>{
    for(const e of [link("old","missing"),link("new","old"),link("withdraw","new"),
      {...withdrawal,universe_id:"foreign"},{...withdrawal,anchor_id:"old"},
      {...withdrawal,anchor_id:"edge"}]) {
      expect(()=>inspectM32AnchorHistory(fixture(),universe,[e])).toThrow();
    }
  });
  it("refuses blank oversized and malformed withdrawal reasons",()=>{
    for(const reason of [" ","x".repeat(161),"\uD800"]) {
      expect(()=>inspectM32AnchorHistory(fixture(),universe,[{...withdrawal,reason}])).toThrow();
    }
  });
  it("preserves source bytes selections and comparison after filtering and reversal",()=>{
    const f=fixture(); const before=JSON.stringify(f); const recordBefore=JSON.stringify(evidence);
    const original=deriveM32Explorer(f,universe,selection,"","all",0);
    const v=deriveM32HistoricalExplorer([...evidence].reverse(),f,universe,selection,"","revoked",0);
    expect(v.comparison).toEqual(original.comparison);
    expect(v.can_write).toBe(false);
    expect(JSON.stringify(f)).toBe(before);
    expect(JSON.stringify(evidence)).toBe(recordBefore);
  });
  it("rejects foreign snapshot or a hidden active cycle before evidence display",()=>{
    const f=fixture();
    expect(()=>inspectM32AnchorHistory(f,"foreign",evidence)).toThrow();
    f.precedences.push({id:"reverse",universe_id:universe,before_anchor_id:"other",after_anchor_id:"new",status:"current",reason:"fictional"});
    expect(()=>deriveM32HistoricalExplorer(evidence,f,universe,selection,"","historical",0)).toThrow();
  });
  it("accepts absent snapshot only without evidence",()=>{
    expect(inspectM32AnchorHistory(null,universe,[]).size).toBe(0);
    expect(()=>inspectM32AnchorHistory(null,universe,evidence)).toThrow();
  });
});
