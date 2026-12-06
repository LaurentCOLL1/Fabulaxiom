import { describe, expect, it } from "vitest";
import type { M32ChronologyProjection } from "./M32ChronologyPreview";
import { compareM32FictionalBatch, projectM32FictionalBatchHandoff } from "./m32FictionalComparisonBatch";

const snapshot: M32ChronologyProjection = {
  universe_id: "fiction", reader_reveal_status: "not_authored",
  anchors: ["A", "B", "C", "D", "E", "past", "a:b", "a", "b:c", "c"].map(id => ({
    id, universe_id: "fiction", time_kind: "unknown" as const, status: id === "past" ? "revoked" as const : "current" as const,
    calendar_name: null, fictional_label: null, precision_text: null, source_revision_id: null,
  })),
  precedences: [
    { id: "p1", universe_id: "fiction", before_anchor_id: "A", after_anchor_id: "B", status: "current", reason: "secret fictional reason" },
    { id: "p2", universe_id: "fiction", before_anchor_id: "B", after_anchor_id: "C", status: "current", reason: "another fictional reason" },
  ], narration: [],
};
const pair = (left_anchor_id: string, right_anchor_id: string) => ({left_anchor_id, right_anchor_id});
const read = (pairs: unknown, source = snapshot, universe = "fiction") => compareM32FictionalBatch(source, universe, pairs);
describe("M3.2 fictional batch and ID-only handoff, no runtime", () => {
  it("preserves explicit order and all four comparison relations", () => {
    const result = read([pair("A","C"), pair("C","A"), pair("B","B"), pair("D","E")]);
    expect(result.comparisons.map(v => v.relation)).toEqual(["before","after","same","incomparable"]);
    expect(result.comparisons[0].witness.map(v => v.precedence_id)).toEqual(["p1","p2"]);
    expect(result.comparisons[1].witness).toEqual(result.comparisons[0].witness);
  });
  it("accepts exactly 1 and 16 requests while refusing 0 and 17", () => {
    for (const n of [1,16]) expect(read(Array.from({length:n}, () => pair("A","B"))).comparisons).toHaveLength(n);
    for (const n of [0,17]) expect(() => read(Array.from({length:n}, () => pair("A","B")))).toThrow();
  });
  it("refuses sparse malformed or additional request fields", () => {
    const sparse = new Array(2); sparse[0] = pair("A","B");
    for (const bad of [null, {}, "AB", sparse, [null], [["A","B"]], [{...pair("A","B"), forged_relation:"before"}], [pair("","B")], [{left_anchor_id:1,right_anchor_id:"B"}]])
      expect(() => read(bad)).toThrow();
  });
  it("fails closed when the final pair is missing revoked or from a foreign universe", () => {
    for (const id of ["missing","past"]) expect(() => read([pair("A","B"),pair("A",id)])).toThrow();
    expect(() => read([pair("A","B")],snapshot,"foreign")).toThrow();
  });
  it("refuses unrelated active cycles before returning any batch", () => {
    const bad: M32ChronologyProjection = {...snapshot, precedences:[...snapshot.precedences,
      {id:"de",universe_id:"fiction",before_anchor_id:"D",after_anchor_id:"E",status:"current",reason:"fiction"},
      {id:"ed",universe_id:"fiction",before_anchor_id:"E",after_anchor_id:"D",status:"current",reason:"fiction"}]};
    expect(() => read([pair("A","B")],bad)).toThrow(/cycle/);
  });
  it("groups only explicit identical unordered pairs with stable original indices", () => {
    const result = read([pair("A","B"),pair("B","C"),pair("B","A"),pair("A","B"),pair("C","C")]);
    expect(result.groups).toEqual([{pair:["A","B"],indices:[0,2,3]},{pair:["B","C"],indices:[1]},{pair:["C","C"],indices:[4]}]);
    expect(result.comparisons).toHaveLength(5);
    expect(result.comparisons.some(v => v.left_anchor_id==="A" && v.right_anchor_id==="C")).toBe(false);
  });
  it("does not collide when identifiers contain delimiters", () => {
    expect(read([pair("a:b","c"),pair("a","b:c"),pair("c","a:b")]).groups.map(g=>g.indices)).toEqual([[0,2],[1]]);
  });
  it("keeps the input snapshot and requested pairs unchanged", () => {
    const pairs = [pair("A","C"),pair("C","A")];
    const before = JSON.stringify([snapshot,pairs]); read(pairs);
    expect(JSON.stringify([snapshot,pairs])).toBe(before);
  });
  it("handoff exposes only explicit IDs and full witness IDs, no reasons or authority", () => {
    const h = projectM32FictionalBatchHandoff(snapshot,"fiction",[pair("C","A")]);
    expect(h.pairs).toEqual([{left_anchor_id:"C",right_anchor_id:"A",relation:"after",witness_precedence_ids:["p1","p2"]}]);
    expect(JSON.stringify(h)).not.toContain("fictional reason");
    expect(h.edit_controls_available).toBe(false);
    expect(h.data_origin).toBe("synthetic_in_memory_only");
  });
  it("recomputes handoff on changed snapshots and rejects invalid input", () => {
    const pairs = [pair("A","C")];
    const changed: M32ChronologyProjection = {...snapshot,precedences:[]};
    expect(projectM32FictionalBatchHandoff(changed,"fiction",pairs).pairs[0]).toMatchObject({relation:"incomparable",witness_precedence_ids:[]});
    expect(()=>projectM32FictionalBatchHandoff(snapshot,"fiction",[pair("A","B"),pair("past","B")])).toThrow();
  });
});
