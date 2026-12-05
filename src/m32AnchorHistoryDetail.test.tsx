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

describe("P3 residual Stage20/21 read-only boundaries",()=>{
  const anchor=(id:string,status:M32ChronologyProjection["anchors"][number]["status"]):M32ChronologyProjection["anchors"][number]=>({
    id,universe_id:"fiction",time_kind:"unknown",status,calendar_name:null,
    fictional_label:null,precision_text:null,source_revision_id:null,
  });
  const snapshot=(...anchors:M32ChronologyProjection["anchors"]):M32ChronologyProjection=>({
    universe_id:"fiction",reader_reveal_status:"not_authored",anchors,precedences:[],narration:[],
  });
  const withdrawn={kind:"withdrawal" as const,universe_id:"fiction",anchor_id:"old",reason:"  motif humain déclaré  "};
  const replaced={kind:"replacement" as const,universe_id:"fiction",anchor_id:"old",replacement_id:"new"};

  it("P3 residual withdrawal reads original historical anchor without deletion",()=>{
    const source=snapshot(anchor("old","revoked"),anchor("other","current"));
    const bytes=JSON.stringify(source);
    expect(inspectM32AnchorHistory(source,"fiction",[withdrawn]).get("old")).toEqual({kind:"withdrawal",reason:withdrawn.reason});
    expect(source.anchors.map(a=>[a.id,a.status])).toEqual([["old","revoked"],["other","current"]]);
    expect(JSON.stringify(source)).toBe(bytes);
  });
  it("P3 residual withdrawal evidence does not append an event",()=>{
    const source=snapshot(anchor("old","revoked"));
    const evidence=[withdrawn];
    const before=JSON.stringify([source,evidence]);
    expect(inspectM32AnchorHistory(source,"fiction",[]).get("old")).toEqual({kind:"missing"});
    const view=inspectM32AnchorHistory(source,"fiction",evidence).get("old");
    expect(view).toStrictEqual({kind:"withdrawal",reason:withdrawn.reason});
    expect(JSON.stringify([source,evidence])).toBe(before);
  });
  it("P3 residual withdrawal refuses absent anchor",()=>{
    const source=snapshot(anchor("old","revoked"));
    const evidence=[{...withdrawn,anchor_id:"absent"}];
    const before=JSON.stringify([source,evidence]);
    expect(()=>inspectM32AnchorHistory(source,"fiction",evidence)).toThrow(/Filiation fictive M3.2 refusée/);
    expect(JSON.stringify([source,evidence])).toBe(before);
  });
  it("P3 residual withdrawal refuses duplicate evidence",()=>{
    const source=snapshot(anchor("old","revoked"),anchor("other","current"));
    for(const second of [withdrawn,{...withdrawn,reason:"autre motif"}]){
      const evidence=[withdrawn,second];
      const before=JSON.stringify([source,evidence]);
      expect(()=>inspectM32AnchorHistory(source,"fiction",evidence)).toThrow(/Filiation fictive M3.2 refusée/);
      expect(JSON.stringify([source,evidence])).toBe(before);
    }
    expect(inspectM32AnchorHistory(source,"fiction",[withdrawn]).get("old")).toEqual({kind:"withdrawal",reason:withdrawn.reason});
  });
  it("P3 residual withdrawal preserves revoked precedence without inferring withdrawal",()=>{
    const source=snapshot(anchor("old","revoked"),anchor("other","current"));
    const edge={id:"p1",universe_id:"fiction",before_anchor_id:"old",after_anchor_id:"other",status:"revoked" as const,reason:"motif de précédence distinct"};
    source.precedences.push(edge);
    const before=JSON.stringify(source);
    expect(inspectM32AnchorHistory(source,"fiction",[]).get("old")).toEqual({kind:"missing"});
    expect(inspectM32AnchorHistory(source,"fiction",[withdrawn]).get("old")).toEqual({kind:"withdrawal",reason:withdrawn.reason});
    expect(source.precedences).toEqual([edge]);
    expect(JSON.stringify(source)).toBe(before);
    const invalid={...source,precedences:[{...edge,status:"current" as const}]};
    const invalidBytes=JSON.stringify(invalid);
    expect(()=>inspectM32AnchorHistory(invalid,"fiction",[withdrawn])).toThrow();
    expect(JSON.stringify(invalid)).toBe(invalidBytes);
  });
  it("P3 residual replacement preserves statuses but has no reason field",()=>{
    const source=snapshot(anchor("old","superseded"),anchor("new","current"));
    const before=JSON.stringify([source,replaced]);
    expect(inspectM32AnchorHistory(source,"fiction",[replaced]).get("old")).toStrictEqual({kind:"replacement",lineage_ids:["old","new"],complete:true});
    expect(inspectM32AnchorHistory(source,"fiction",[replaced]).get("new")).toBeUndefined();
    expect(source.anchors.map(a=>a.status)).toEqual(["superseded","current"]);
    expect(JSON.stringify([source,replaced])).toBe(before);
  });
  it("P3 residual multistep lineage exposes ids without event ids or motives",()=>{
    const source=snapshot(anchor("old","superseded"),anchor("new","superseded"),anchor("end","current"));
    const evidence=[replaced,{...replaced,anchor_id:"new",replacement_id:"end"}];
    const before=JSON.stringify([source,evidence]);
    const view=inspectM32AnchorHistory(source,"fiction",evidence);
    expect(view.get("old")).toStrictEqual({kind:"replacement",lineage_ids:["old","new","end"],complete:true});
    expect(view.get("new")).toStrictEqual({kind:"replacement",lineage_ids:["new","end"],complete:true});
    expect(view.get("end")).toBeUndefined();
    expect(inspectM32AnchorHistory(source,"fiction",[replaced]).get("old")).toStrictEqual({kind:"replacement",lineage_ids:["old","new"],complete:false});
    expect(JSON.stringify([source,evidence])).toBe(before);
  });
});
