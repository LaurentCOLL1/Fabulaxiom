import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import M32WorldOrderComparison, {
  compareM32WorldOrder, M32StrictWindowPreview,
} from "./M32WorldOrderComparison";
import type { M32ChronologyProjection } from "./M32ChronologyPreview";

const original: M32ChronologyProjection = {
  universe_id: "world-a",
  reader_reveal_status: "not_authored",
  anchors: [
    ...["A", "B", "C", "D", "E"].map(id => ({
      id, universe_id: "world-a", time_kind: "unknown" as const,
      status: "current" as const, calendar_name: null,
      fictional_label: null, precision_text: null, source_revision_id: null,
    })),
    { id: "past", universe_id: "world-a", time_kind: "unknown" as const,
      status: "revoked" as const, calendar_name: null,
      fictional_label: null, precision_text: null, source_revision_id: null },
  ],
  precedences: [
    { id: "human-1", universe_id: "world-a", before_anchor_id: "A",
      after_anchor_id: "B", status: "current", reason: "Raison 1" },
    { id: "human-2", universe_id: "world-a", before_anchor_id: "B",
      after_anchor_id: "C", status: "current", reason: "Raison 2" },
    { id: "history-only", universe_id: "world-a", before_anchor_id: "A",
      after_anchor_id: "D", status: "revoked", reason: "Ancienne raison" },
  ],
  narration: [],
};
function read(snapshot: M32ChronologyProjection = original, left="A", right="C") {
  return compareM32WorldOrder(snapshot, "world-a", left, right);
}
function view(snapshot: M32ChronologyProjection | null = original, left="A",
  right="C", universe="world-a"): string {
  return renderToStaticMarkup(createElement(M32WorldOrderComparison, {
    expectedUniverseId: universe, snapshot,
    leftAnchorId: left, rightAnchorId: right,
  }));
}
function windowView(lowerAnchorId: string, eventAnchorId: string, upperAnchorId: string,
  snapshot: M32ChronologyProjection = original): string {
  return renderToStaticMarkup(createElement(M32StrictWindowPreview, {
    expectedUniverseId: "world-a", snapshot, lowerAnchorId, eventAnchorId, upperAnchorId,
  }));
}
const addedEdge = (before: string, after: string, id: string) => ({
  id, universe_id: "world-a", before_anchor_id: before, after_anchor_id: after,
  status: "current" as const, reason: "Motif inventé",
});

describe("M3.2 invented world-order comparison, no production source", () => {
  it("proves direct before with exact authored edge identity", () => {
    const v = read(original, "A", "B");
    expect(v.relation).toBe("before");
    expect(v.witness.map(x => x.precedence_id)).toEqual(["human-1"]);
    for (const [html, edge] of [
      [windowView("B", "A", "C"), "human-1"],
      [windowView("A", "C", "B"), "human-2"],
    ]) {
      expect(html).toContain("Intervalle strict impossible");
      expect(html).toContain(edge);
    }
  });
  it("proves transitive before with a human edge-by-edge witness", () => {
    const v = read();
    expect(v.relation).toBe("before");
    expect(v.witness.map(x => x.precedence_id)).toEqual(["human-1", "human-2"]);
    expect(v.witness.map(x => x.human_reason)).toEqual(["Raison 1", "Raison 2"]);
    const bytes = JSON.stringify(original);
    expect(windowView("A", "B", "C")).toContain("Intervalle confirmé");
    const html = windowView("C", "D", "A");
    expect(html).toContain("Intervalle strict impossible");
    expect(html).toMatch(/human-1.*Raison 1.*human-2.*Raison 2/);
    expect(html).not.toContain("<button");
    expect(JSON.stringify(original)).toBe(bytes);
  });
  it("returns after with the witness still oriented before to after", () => {
    const v = read(original, "C", "A");
    expect(v.relation).toBe("after");
    expect(v.witness[0].before_anchor_id).toBe("A");
    expect(v.witness[1].after_anchor_id).toBe("C");
  });
  it("identical current ID returns same without invented precedence", () => {
    expect(read(original, "B", "B")).toMatchObject({ relation: "same", witness: [] });
    const html = windowView("A", "A", "C");
    expect(html).toContain("La même ancre");
    expect(html).not.toContain("<ol>");
  });
  it("declares disconnected events incomparable, never false calendar order", () => {
    expect(read(original, "C", "E")).toMatchObject({
      relation: "incomparable", witness: [],
    });
  });
  it("never promotes a revoked old edge into the current graph", () => {
    expect(read(original, "A", "D").relation).toBe("incomparable");
    const html = windowView("A", "D", "C");
    expect(html).toContain("Ordre indéterminé");
    expect(html).not.toContain("Ancienne raison");
  });
  it("never compares a revoked source ID, including with itself", () => {
    expect(() => read(original, "past", "past")).toThrow();
    expect(() => read(original, "A", "past")).toThrow();
    for (const id of ["past", "absent"]) {
      const html = windowView("C", id, "A");
      expect(html).toContain("Vérification refusée");
      expect(html).not.toContain("Raison 1");
    }
  });
  it("refuses a relation labeled current that points at historical source", () => {
    const bad = { ...original, precedences: [...original.precedences,
      addedEdge("past", "A", "broken")],
    };
    expect(() => read(bad)).toThrow();
  });
  it("refuses a cycle involving the selected pair", () => {
    const bad = { ...original, precedences: [...original.precedences,
      addedEdge("C", "A", "cycle")],
    };
    expect(() => read(bad)).toThrow(/cycle/);
  });
  it("refuses an unrelated active cycle, rather than exposing partial proof", () => {
    const bad = { ...original, precedences: [...original.precedences,
      addedEdge("D", "E", "de"), addedEdge("E", "D", "ed"),
      addedEdge("E", "A", "tail-not-in-cycle")],
    };
    expect(() => read(bad)).toThrow(/cycle/);
    expect(windowView("A", "B", "C", bad)).toContain("Vérification refusée");
    for (const html of [view(bad), windowView("A", "B", "C", bad)]) {
      expect(html).toContain("Relations actives en conflit");
      expect(html).toContain("<code>de</code>");
      expect(html).toContain("<code>ed</code>");
      expect(html).not.toContain("tail-not-in-cycle");
      expect(html).not.toContain("human-1");
      expect(html).not.toContain("history-only");
      expect(html).not.toContain('role="status"');
    }
  });
  it("refuses duplicated active endpoint pairs with different edge IDs", () => {
    const bad = { ...original, precedences: [...original.precedences,
      addedEdge("A", "B", "another-id")],
    };
    expect(() => read(bad)).toThrow(/doublonnée/);
    const html = view(bad);
    expect(html).toContain("<code>human-1</code>");
    expect(html).toContain("<code>another-id</code>");
    expect(html).not.toContain("<code>human-2</code>");
    const mixed = { ...bad, precedences: [...bad.precedences,
      { ...addedEdge("A", "B", "foreign-edge"), universe_id: "world-b" }] };
    expect(view(mixed)).toContain("Comparaison refusée");
    expect(view(mixed)).not.toContain("Relations actives en conflit");
    expect(view(mixed)).not.toContain("another-id");
  });
  it("refuses dangling, foreign Universe and self edges through base decoder", () => {
    for (const edge of [
      { ...original.precedences[0], after_anchor_id: "absent" },
      { ...original.precedences[0], universe_id: "world-b" },
      { ...original.precedences[0], after_anchor_id: "A" },
    ]) {
      expect(() => read({ ...original, precedences: [edge] })).toThrow();
    }
    const self = { ...original, precedences: [addedEdge("A", "A", "self-link")] };
    expect(view(self)).toContain("<code>A</code> avant <code>A</code>");
    expect(view(self)).toContain("<code>self-link</code>");
  });
  it("refuses a selection not present, blank, or from another Universe", () => {
    expect(() => read(original, "absent", "B")).toThrow();
    expect(() => read(original, "", "B")).toThrow();
    expect(() => compareM32WorldOrder(original, "world-b", "A", "B")).toThrow();
  });
  it("rejects 257-character selected IDs but permits exactly 256 in fictional data", () => {
    const limit = "x".repeat(256);
    const tooLong = limit + "x";
    const astral = "💠".repeat(256); // 256 code points, 512 UTF-16 units.
    const astralTooLong = astral + "💠";
    const withBoundary = { ...original, anchors: [
      ...original.anchors,
      { ...original.anchors[0], id: limit },
      { ...original.anchors[0], id: tooLong },
      { ...original.anchors[0], id: astral },
      { ...original.anchors[0], id: astralTooLong },
    ] };
    for (const valid of [limit, astral]) {
      expect(read(withBoundary, valid, "B")).toMatchObject({
        relation: "incomparable", witness: [],
      });
    }
    for (const [left, right] of [
      [tooLong, "B"], ["B", tooLong], [tooLong, tooLong],
      [astralTooLong, "B"], ["B", astralTooLong],
    ]) {
      expect(() => read(withBoundary, left, right))
        .toThrow("256 caractères maximum");
      const html = view(withBoundary, left, right);
      expect(html).toContain("Comparaison refusée");
      expect(html).not.toContain("Raison 1");
      expect(html).not.toContain(tooLong);
    }
  });

  it("does not treat fictional labels, identity sort or narration as order", () => {
    const altered: M32ChronologyProjection = {
      ...original,
      anchors: original.anchors.map(a => a.id === "D" ? {
        ...a, time_kind: "exact", fictional_label: "Première cloche",
        calendar_name: "Une année inventée",
      } : a),
      narration: [{ scene_id: "scene-1", universe_id: "world-a", novel_id: "novel",
        novel_title: "Livre", chapter_id: "chapter", chapter_title: "Chapitre",
        chapter_order: 0, scene_order: 0, scene_title: "Scène A" }],
    };
    expect(read(altered, "D", "C").relation).toBe("incomparable");
  });
  it("chooses the shortest stable witness rather than inferred complete ranking", () => {
    const extra = { ...original, precedences: [
      ...original.precedences,
      addedEdge("A", "C", "human-direct"),
    ] };
    expect(read(extra).witness.map(x => x.precedence_id)).toEqual(["human-direct"]);
  });
  it("uses stable edge IDs for equal-length alternative witnesses", () => {
    const extra = { ...original, precedences: [
      addedEdge("A", "D", "z-edge"), addedEdge("D", "C", "z-end"),
      addedEdge("A", "B", "a-edge"), addedEdge("B", "C", "a-end"),
    ] };
    expect(read(extra).witness.map(x => x.precedence_id)).toEqual(["a-edge", "a-end"]);
  });
  it("documents the stable ID tie-break despite insertion order and revoked shortcuts", () => {
    const edges = [
      addedEdge("A", "D", "z-route"), addedEdge("D", "C", "z-tail"),
      addedEdge("A", "B", "a-route"), addedEdge("B", "C", "a-tail"),
      { ...addedEdge("A", "C", "0-old-direct"), status: "revoked" as const },
    ];
    const first = { ...original, precedences: edges };
    const reversed = { ...first, precedences: [...edges].reverse() };
    const originalBytes = JSON.stringify(first);
    for (const fixture of [first, reversed]) {
      expect(read(fixture).witness.map(step => step.precedence_id))
        .toEqual(["a-route", "a-tail"]);
      expect(read(fixture).witness_selection_policy)
        .toBe("shortest_active_chain_then_edge_id");
      expect(view(fixture)).toContain("pas par ordre de saisie");
      expect(view(fixture)).not.toContain("0-old-direct");
      expect(view(fixture)).not.toMatch(/<(button|input|form|textarea)\b/);
    }
    expect(JSON.stringify(first)).toBe(originalBytes);
    const shorter = { ...first, precedences: [
      ...edges, addedEdge("A", "C", "zz-new-direct"),
    ] };
    expect(read(shorter).witness.map(step => step.precedence_id))
      .toEqual(["zz-new-direct"]);
    expect(read(original, "B", "B")).toMatchObject({
      relation: "same", witness: [],
      witness_selection_policy: "shortest_active_chain_then_edge_id",
    });
    expect(read(original, "D", "E")).toMatchObject({
      relation: "incomparable", witness: [],
      witness_selection_policy: "shortest_active_chain_then_edge_id",
    });
  });
  it("uses Unicode scalar order for equal-length synthetic witnesses", () => {
    const ascii = { ...original, precedences: [
      addedEdge("A", "D", "a-start"), addedEdge("D", "C", "a-end"),
      addedEdge("A", "B", "Z-start"), addedEdge("B", "C", "Z-end"),
    ] };
    // U+005A ('Z') precedes U+0061 ('a'), regardless of locale.
    for (const edges of [ascii.precedences, [...ascii.precedences].reverse()]) {
      expect(read({ ...ascii, precedences: edges }).witness.map(x => x.precedence_id))
        .toEqual(["Z-start", "Z-end"]);
    }
    const astral = { ...original, precedences: [
      addedEdge("A", "D", "💠-start"), addedEdge("D", "C", "💠-end"),
      addedEdge("A", "B", "\uE000-start"), addedEdge("B", "C", "\uE000-end"),
    ] };
    // U+E000 precedes U+1F4A0, unlike UTF-16 code-unit order.
    const revoked = { ...addedEdge("A", "C", "0-old-direct"), status: "revoked" as const };
    const fixture = { ...astral, precedences: [revoked, ...astral.precedences] };
    for (const edges of [fixture.precedences, [...fixture.precedences].reverse()]) {
      const result = read({ ...fixture, precedences: edges });
      expect(result.witness.map(x => x.precedence_id))
        .toEqual(["\uE000-start", "\uE000-end"]);
      expect(result.witness_selection_policy).toBe("shortest_active_chain_then_edge_id");
    }
    expect(view(fixture)).not.toContain("0-old-direct");
  });

  it("displays the authored justification chain and read-only status", () => {
    const html = view();
    expect(html).toContain("Avant : précédence humaine");
    expect(html).toContain("human-1");
    expect(html).toContain("human-2");
    expect(html).toContain("Raison 1");
    expect(html).toContain("Raison 2");
    expect(html).not.toMatch(/<(button|input|form|textarea)\b/);
  });
  it("displays explicit incomparable state with no fictional witness", () => {
    const html = view(original, "D", "E");
    expect(html).toContain("Ordre indéterminé");
    expect(html).toContain("Aucune chaîne de précédences");
    expect(html).not.toContain("Raison 1");
  });
  it("empty view never tries an application fallback", () => {
    expect(view(null)).toContain("aucune donnée synthétique fournie");
  });
  it("invalid view refuses without leaking historical reasons", () => {
    const v = view(original, "past", "B");
    expect(v).toContain("Comparaison refusée");
    expect(v).not.toContain("Raison 1");
  });
  it("escapes script-like human authored reason text", () => {
    const bad = { ...original, precedences: original.precedences.map(e => ({
      ...e, reason: "<script>bad()</script>",
    })) };
    const html = view(bad);
    expect(html).not.toContain("<script>");
    expect(html).toContain("&lt;script&gt;");
  });
  it("never mutates the submitted synthetic snapshot or its arrays", () => {
    const before = JSON.stringify(original);
    read();
    view();
    expect(JSON.stringify(original)).toBe(before);
  });
  it("explicitly denies edit controls and real-data provenance on outputs", () => {
    const v = read();
    expect(v.edit_controls_available).toBe(false);
    expect(v.data_origin).toBe("synthetic_in_memory_only");
  });
  it("can compare 512 invented anchors with no invented edge ordering", () => {
    const fixture = {
      ...original,
      anchors: Array.from({ length: 512 }, (_, i) => ({
        ...original.anchors[0], id: "fiction-" + String(i),
      })),
      precedences: [],
    };
    expect(read(fixture, "fiction-0", "fiction-511").relation).toBe("incomparable");
  });
  it("exhaustively checks all five-event active DAGs against an independent path oracle", () => {
    // Five fictional events have ten possible before/after pairs and 2^10
    // acyclic subsets; no operator data, IPC, dates or persistence.
    const ids = ["A", "B", "C", "D", "E"];
    const pairs: { before: string; after: string }[] = [];
    for (let i = 0; i < ids.length; i += 1) {
      for (let j = i + 1; j < ids.length; j += 1) {
        pairs.push({ before: ids[i], after: ids[j] });
      }
    }
    expect(pairs).toHaveLength(10);
    const allEdges = pairs.map(({ before, after }, index) => ({
      ...addedEdge(before, after, "edge-" + String(index).padStart(2, "0")),
      reason: "Motif humain " + String(index),
    }));
    // Historical direct assertions must not become a shortcut.
    const historical = {
      ...addedEdge("A", "E", "historical-direct"),
      status: "revoked" as const,
    };

    // Intentionally independent of breadth-first search or sorting adjacency:
    // enumerate every A->E simple path, then choose fewest edges and
    // lexical edge IDs. The DAG structure makes recursion finite.
    function oracle(edges: typeof allEdges): string[] | null {
      const successors = new Map<string, typeof allEdges>();
      for (const edge of edges) {
        const previous = successors.get(edge.before_anchor_id) ?? [];
        successors.set(edge.before_anchor_id, [...previous, edge]);
      }
      const paths: string[][] = [];
      function enumerate(at: string, used: string[]): void {
        if (at === "E") {
          paths.push(used);
          return;
        }
        for (const edge of successors.get(at) ?? []) {
          enumerate(edge.after_anchor_id, [...used, edge.id]);
        }
      }
      enumerate("A", []);
      paths.sort((a, b) => {
        if (a.length !== b.length) return a.length - b.length;
        for (let i = 0; i < a.length; i += 1) {
          if (a[i] !== b[i]) return a[i] < b[i] ? -1 : 1;
        }
        return 0;
      });
      return paths[0] ?? null;
    }

    for (let mask = 0; mask < (1 << pairs.length); mask += 1) {
      const selected = allEdges.filter((_, i) => (mask & (1 << i)) !== 0);
      const expected = oracle(selected);
      for (const arranged of [selected, [...selected].reverse()]) {
        const fixture: M32ChronologyProjection = {
          ...original, precedences: [...arranged, historical],
        };
        const fixtureBytes = JSON.stringify(fixture);
        const forward = read(fixture, "A", "E");
        const backward = read(fixture, "E", "A");
        expect(forward.relation).toBe(expected ? "before" : "incomparable");
        expect(backward.relation).toBe(expected ? "after" : "incomparable");
        expect(forward.witness.map(step => step.precedence_id))
          .toEqual(expected ?? []);
        expect(backward.witness.map(step => step.precedence_id))
          .toEqual(expected ?? []);
        expect(forward.witness.map(step => step.human_reason))
          .toEqual(expected?.map(id => allEdges.find(e => e.id === id)!.reason) ?? []);
        expect(forward.witness_selection_policy)
          .toBe("shortest_active_chain_then_edge_id");
        expect(forward.data_origin).toBe("synthetic_in_memory_only");
        expect(forward.edit_controls_available).toBe(false);
        expect(JSON.stringify(fixture)).toBe(fixtureBytes);
        expect(forward.witness.map(step => step.precedence_id))
          .not.toContain("historical-direct");
      }
    }
  });

  it("exhaustively refuses cyclic four-vertex directed graphs, with no partial conclusion", () => {
    // 4 fictitious current anchors, 12 possible non-self directed arcs,
    // 2^12=4096 finite graphs, including cycles and contradictory directions.
    const names = ["A", "B", "C", "D"];
    const oriented = names.flatMap(before => names
      .filter(after => after !== before)
      .map(after => ({ before, after })));
    expect(oriented).toHaveLength(12);
    const all = oriented.map(({ before, after }) =>
      addedEdge(before, after, "arc-" + before + "-" + after));
    const retired = {
      ...addedEdge("C", "A", "revoked-shortcut"), status: "revoked" as const,
    };

    // Independent DFS oracle: recursion-stack cycle detection and reachability,
    // not the product's in-degree/toposort or breadth-first witness algorithm.
    function graphFrom(edges: typeof all): Map<string, string[]> {
      const graph = new Map<string, string[]>(names.map(n => [n, []]));
      for (const e of edges) graph.get(e.before_anchor_id)!.push(e.after_anchor_id);
      return graph;
    }
    function hasCycle(graph: ReadonlyMap<string, readonly string[]>): boolean {
      const entered = new Set<string>();
      const finished = new Set<string>();
      function visit(node: string): boolean {
        if (entered.has(node)) return true;
        if (finished.has(node)) return false;
        entered.add(node);
        for (const next of graph.get(node) ?? []) {
          if (visit(next)) return true;
        }
        entered.delete(node);
        finished.add(node);
        return false;
      }
      return names.some(name => visit(name));
    }
    function reaches(graph: ReadonlyMap<string, readonly string[]>,
      origin: string, destination: string): boolean {
      const visited = new Set<string>();
      const pending = [origin];
      while (pending.length) {
        const at = pending.pop()!;
        if (at === destination) return true;
        if (visited.has(at)) continue;
        visited.add(at);
        pending.push(...(graph.get(at) ?? []));
      }
      return false;
    }

    let cyclic = 0;
    let acyclic = 0;
    for (let mask = 0; mask < 1 << all.length; mask += 1) {
      const active = all.filter((_, i) => (mask & (1 << i)) !== 0);
      const graph = graphFrom(active);
      const cycle = hasCycle(graph);
      if (cycle) cyclic += 1;
      else acyclic += 1;
      const forward = reaches(graph, "A", "C");
      const backward = reaches(graph, "C", "A");
      for (const ordered of [active, [...active].reverse()]) {
        const fixture: M32ChronologyProjection = {
          ...original, precedences: [retired, ...ordered],
        };
        const before = JSON.stringify(fixture);
        if (cycle) {
          expect(() => read(fixture, "A", "C")).toThrow(/cycle/);
          // Fail closed even if the requested anchors are the same,
          // or an unrelated E is not part of this directed subgraph.
          expect(() => read(fixture, "E", "E")).toThrow(/cycle/);
          const html = view(fixture, "A", "C");
          expect(html).toContain("Comparaison refusée");
          expect(html).not.toContain("revoked-shortcut");
          expect(html).not.toMatch(/<(button|input|form|textarea)\b/);
        } else {
          expect(forward && backward).toBe(false);
          const left = read(fixture, "A", "C");
          const right = read(fixture, "C", "A");
          const relation = forward ? "before" : backward ? "after" : "incomparable";
          expect(left.relation).toBe(relation);
          expect(right.relation).toBe(
            relation === "before" ? "after" :
            relation === "after" ? "before" : "incomparable");
          expect(left.witness.every(step =>
            active.some(edge => edge.id === step.precedence_id))).toBe(true);
          expect(left.witness.map(step => step.precedence_id))
            .not.toContain("revoked-shortcut");
          expect(read(fixture, "E", "E")).toMatchObject({relation: "same", witness: []});
          expect(left.edit_controls_available).toBe(false);
          expect(left.data_origin).toBe("synthetic_in_memory_only");
        }
        expect(JSON.stringify(fixture)).toBe(before);
      }
    }
    expect(cyclic + acyclic).toBe(4096);
    expect(cyclic).toBeGreaterThan(0);
    expect(acyclic).toBeGreaterThan(0);
  }, 30000);


  it("Stage21 exact dates in the same fictional calendar remain incomparable", () => {
    const snapshot: M32ChronologyProjection = {
      ...original, anchors: original.anchors.slice(0, 2).map((a,i) => ({
        ...a, time_kind: "exact", calendar_name: "Lunes",
        fictional_label: i === 0 ? "999" : "001",
      })), precedences: [],
    };
    const bytes = JSON.stringify(snapshot);
    expect(read(snapshot,"A","B")).toMatchObject({relation:"incomparable",witness:[]});
    expect(read(snapshot,"B","A")).toMatchObject({relation:"incomparable",witness:[]});
    expect(JSON.stringify(snapshot)).toBe(bytes);
  });
  it("Stage21 exact dates in distinct fictional calendars remain incomparable", () => {
    const snapshot: M32ChronologyProjection = {
      ...original, anchors: original.anchors.slice(0, 2).map((a,i) => ({
        ...a, time_kind: "exact", calendar_name: i === 0 ? "Lunes" : "Marées",
        fictional_label: i === 0 ? "12" : "1",
      })), precedences: [],
    };
    const bytes = JSON.stringify(snapshot);
    expect(read(snapshot,"A","B")).toMatchObject({relation:"incomparable",witness:[]});
    expect(read(snapshot,"B","A")).toMatchObject({relation:"incomparable",witness:[]});
    expect(JSON.stringify(snapshot)).toBe(bytes);
  });

});

describe("P3 long fictional witness boundaries", () => {
  const id = (i: number) => "node-" + String(i).padStart(3, "0");
  const link = (i: number) => "link-" + String(i).padStart(3, "0");
  function chain(length: number): M32ChronologyProjection {
    return {
      ...original,
      anchors: Array.from({ length: length + 1 }, (_, i) => ({
        ...original.anchors[0], id: id(i),
      })),
      precedences: Array.from({ length }, (_, i) => ({
        ...addedEdge(id(i), id(i + 1), link(i)), reason: "Motif explicite " + i,
      })).reverse(),
    };
  }
  it("P3 long witness retains all 72 links and 73 contiguous nodes", () => {
    const fixture = chain(72);
    const bytes = JSON.stringify(fixture);
    const result = read(fixture, id(0), id(72));
    expect(result.relation).toBe("before");
    expect(result.witness).toEqual(Array.from({ length: 72 }, (_, i) => ({
      precedence_id: link(i), before_anchor_id: id(i), after_anchor_id: id(i + 1),
      human_reason: "Motif explicite " + i,
    })));
    expect(new Set(result.witness.flatMap(s => [s.before_anchor_id, s.after_anchor_id])).size).toBe(73);
    expect(JSON.stringify(fixture)).toBe(bytes);
  });
  it("P3 long witness reverses relation without reversing authored links", () => {
    const fixture = chain(72);
    const before = read(fixture, id(0), id(72));
    const after = read(fixture, id(72), id(0));
    expect(after).toEqual({ ...before, left_anchor_id: id(72), right_anchor_id: id(0), relation: "after" });
    expect(after.witness[0].before_anchor_id).toBe(id(0));
    expect(after.witness[71].after_anchor_id).toBe(id(72));
  });
  it("P3 long witness keeps the full 511 link boundary without a cursor", () => {
    const fixture = chain(511);
    const bytes = JSON.stringify(fixture);
    const result = read(fixture, id(0), id(511));
    expect(result.relation).toBe("before");
    expect(result.witness.map(s => s.precedence_id)).toEqual(Array.from({ length: 511 }, (_, i) => link(i)));
    expect(Object.keys(result).sort()).toEqual([
      "data_origin", "edit_controls_available", "left_anchor_id", "relation",
      "right_anchor_id", "witness", "witness_selection_policy",
    ]);
    expect(JSON.stringify(fixture)).toBe(bytes);
  });
  it("P3 long witness renders all 72 ordered list items without pagination", () => {
    const fixture = chain(72);
    const html = view(fixture, id(72), id(0));
    expect(html).toContain("Après : précédence humaine");
    expect(html.match(/<li>/g)).toHaveLength(72);
    let offset = -1;
    for (let i = 0; i < 72; i += 1) {
      const next = html.indexOf("<code>" + link(i) + "</code>");
      expect(next).toBeGreaterThan(offset);
      offset = next;
    }
    expect(html).not.toMatch(/<(button|input|form|textarea|select)\b/);
  });
  it("P3 long witness excludes anchor metadata but retains declared edge reasons", () => {
    const fixture: M32ChronologyProjection = {
      ...chain(72),
      anchors: chain(72).anchors.map((a, i) => ({
        ...a, time_kind: "exact", fictional_label: "LABEL_PRIVATE_" + i,
        calendar_name: "CALENDAR_PRIVATE_" + i, source_revision_id: "REVISION_PRIVATE_" + i,
      })),
    };
    const result = read(fixture, id(0), id(72));
    const json = JSON.stringify(result);
    const html = view(fixture, id(0), id(72));
    for (const token of ["LABEL_PRIVATE_", "CALENDAR_PRIVATE_", "REVISION_PRIVATE_"]) {
      expect(json).not.toContain(token);
      expect(html).not.toContain(token);
    }
    expect(result.witness.map(s => s.human_reason)).toEqual(Array.from({length:72}, (_, i) => "Motif explicite " + i));
    expect(html).toContain("Motif explicite 71");
    expect(result.edit_controls_available).toBe(false);
  });
  it("P3 long witness refuses to bridge a revoked middle link", () => {
    const base = chain(72);
    const fixture: M32ChronologyProjection = {
      ...base, precedences: base.precedences.map(e => e.id === link(35) ? {...e, status:"revoked"} : e),
    };
    const bytes = JSON.stringify(fixture);
    for (const [a,b] of [[id(0),id(72)],[id(72),id(0)]]) {
      expect(read(fixture,a,b)).toMatchObject({relation:"incomparable",witness:[]});
    }
    expect(read(fixture,id(0),id(35)).witness).toHaveLength(35);
    expect(read(fixture,id(36),id(72)).witness).toHaveLength(36);
    expect(JSON.stringify(fixture)).toBe(bytes);
  });
  it("P3 long witness rejects an unrelated malformed edge before showing a chain", () => {
    const base = chain(72);
    const fixture = {
      ...base, precedences: [...base.precedences, addedEdge(id(71),"absent","bad-unrelated")],
    };
    const bytes = JSON.stringify(fixture);
    expect(() => read(fixture,id(0),id(10))).toThrow();
    const html = view(fixture,id(0),id(10));
    expect(html).toContain("Comparaison refusée");
    expect(html).not.toContain(link(0));
    expect(html).not.toContain("Motif explicite");
    expect(JSON.stringify(fixture)).toBe(bytes);
  });
});

describe("P3 selected identity input boundaries", () => {
  // A typed caller normally supplies strings. The cast intentionally exercises
  // runtime validation of an untrusted, purely invented input.
  function rejectSelected(candidate: unknown): void {
    const invalid = candidate as string;
    const bytes = JSON.stringify(original);
    for (const [left, right] of [[invalid, "C"], ["A", invalid]]) {
      // Do not use read/view default arguments: undefined must reach the validator.
      expect(() => compareM32WorldOrder(original, "world-a", left, right))
        .toThrow("256 caractères maximum");
      const html = renderToStaticMarkup(createElement(M32WorldOrderComparison, {
        expectedUniverseId: "world-a", snapshot: original,
        leftAnchorId: left, rightAnchorId: right,
      }));
      expect(html).toContain("Comparaison refusée");
      expect(html).not.toContain("human-1");
      expect(html).not.toContain("Raison 1");
    }
    expect(JSON.stringify(original)).toBe(bytes);
  }
  it("P3 selected identity rejects null and undefined on either side", () => {
    for (const candidate of [null, undefined]) rejectSelected(candidate);
  });
  it("P3 selected identity rejects both booleans without coercion", () => {
    for (const candidate of [true, false]) rejectSelected(candidate);
  });
  it("P3 selected identity rejects numbers without coercion", () => {
    for (const candidate of [4, 0, -1, NaN, Infinity]) rejectSelected(candidate);
  });
  it("P3 selected identity rejects empty and whitespace-only strings", () => {
    for (const candidate of ["", "  ", "\t\n", "\u00a0"]) rejectSelected(candidate);
  });
  it("P3 selected identity rejects objects and arrays without coercion", () => {
    for (const candidate of [{ id: "A" }, ["A"], {}]) rejectSelected(candidate);
  });
  it("P3 selected identity rejects excessive and malformed Unicode strings", () => {
    for (const candidate of ["x".repeat(257), "💠".repeat(257), "\uD800", "\uDC00"]) rejectSelected(candidate);
  });
});
