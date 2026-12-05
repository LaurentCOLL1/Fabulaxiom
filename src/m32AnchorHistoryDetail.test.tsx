import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import Explorer, { M32AnchorHistoryDetail } from "./M32SyntheticEventExplorer";
import type { M32ChronologyProjection } from "./M32ChronologyPreview";
import { inspectM32AnchorHistory } from "./m32AnchorHistoryInspection";

describe("Stage24 explicit fictional history presentation",()=>{
  it("renders explicit complete and incomplete chains without implying chronological order",()=>{
    for(const complete of [true,false]){
      const html=renderToStaticMarkup(createElement(M32AnchorHistoryDetail,{
        history:{kind:"replacement",lineage_ids:["old","new"],complete},status:"superseded"}));
      expect(html).toContain("<code>old</code>");
      expect(html).toContain("<code>new</code>");
      expect(html).toContain(complete?"Chaîne fournie terminée":"Filiation fournie incomplète");
    }
  });
  it("escapes literal withdrawal reason and distinguishes missing evidence",()=>{
    const html=renderToStaticMarkup(createElement(M32AnchorHistoryDetail,{
      history:{kind:"withdrawal",reason:"  <script>fake()</script>  "},status:"revoked"}));
    expect(html).toContain("&lt;script&gt;fake()&lt;/script&gt;");
    expect(html).not.toContain("<script>");
    expect(html).toContain("white-space:pre-wrap");
    expect(renderToStaticMarkup(createElement(M32AnchorHistoryDetail,{
      history:{kind:"missing"},status:"revoked"}))).toContain("Motif de retrait non fourni");
    expect(renderToStaticMarkup(createElement(M32AnchorHistoryDetail,{
      history:{kind:"missing"},status:"superseded"}))).toContain("Filiation non fournie");
  });
  it("refuses incompatible evidence before any explorer row or control is exposed",()=>{
    const snapshot:M32ChronologyProjection={universe_id:"fiction",reader_reveal_status:"not_authored",
      anchors:[{id:"old",universe_id:"fiction",time_kind:"unknown",status:"revoked",
        calendar_name:null,fictional_label:null,precision_text:null,source_revision_id:null}],
      precedences:[],narration:[]};
    const html=renderToStaticMarkup(createElement(Explorer,{scenarioKey:"test",
      snapshot,expectedUniverseId:"fiction",historyEvidence:[
        {kind:"withdrawal",anchor_id:"old",universe_id:"foreign",reason:"refused"}]}));
    expect(html).toContain("Exploration refusée");
    expect(html).not.toContain("Événements filtrés");
    expect(html).not.toContain("refused");
  });

  it("P3 scoped lineage rejects absent evidence endpoints without inventing a missing selection",()=>{
    const snapshot:M32ChronologyProjection={universe_id:"fiction",reader_reveal_status:"not_authored",
      anchors:[{id:"old",universe_id:"fiction",time_kind:"unknown",status:"superseded",
        calendar_name:null,fictional_label:null,precision_text:null,source_revision_id:null},
        {id:"new",universe_id:"fiction",time_kind:"unknown",status:"current",
        calendar_name:null,fictional_label:null,precision_text:null,source_revision_id:null}],
      precedences:[],narration:[]};
    const valid = {kind:"replacement" as const,anchor_id:"old",universe_id:"fiction",replacement_id:"new"};
    const before = JSON.stringify(snapshot);
    const view = inspectM32AnchorHistory(snapshot,"fiction",[valid]);
    expect(view.get("old")).toEqual({kind:"replacement",lineage_ids:["old","new"],complete:true});
    expect(view.get("absent")).toBeUndefined();
    expect(view.get("new")).toBeUndefined();
    for(const evidence of [[{...valid,anchor_id:"absent"}],[{...valid,replacement_id:"absent"}],
      [valid,{...valid,anchor_id:"absent"}]]){
      const bytes=JSON.stringify(evidence);
      expect(()=>inspectM32AnchorHistory(snapshot,"fiction",evidence)).toThrow(/Filiation fictive M3.2 refusée/);
      expect(JSON.stringify(evidence)).toBe(bytes);
    }
    expect(JSON.stringify(snapshot)).toBe(before);
  });

});
