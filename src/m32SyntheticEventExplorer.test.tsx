import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import Explorer, {
  deriveM32Explorer, M32_EXPLORER_PAGE_SIZE,
} from "./M32SyntheticEventExplorer";
import type { M32ChronologyProjection } from "./M32ChronologyPreview";
import type { M32ConsultationSelection } from "./M32ChronologyConsultation";

const invented: M32ChronologyProjection = {
  universe_id: "fiction",
  reader_reveal_status: "not_authored",
  anchors: [
    ...Array.from({ length: 21 }, (_, i) => ({
      id: "N" + String(i + 1).padStart(2, "0"), universe_id: "fiction",
      time_kind: "unknown" as const, status: "current" as const,
      calendar_name: null, fictional_label: null, precision_text: null,
      source_revision_id: null,
    })),
    { id: "old", universe_id: "fiction", time_kind: "exact",
      status: "superseded", calendar_name: "Fiction",
      fictional_label: "La Vague", precision_text: null, source_revision_id: "fiction-r1" },
    { id: "same-name", universe_id: "fiction", time_kind: "exact",
      status: "current", calendar_name: "Fiction",
      fictional_label: "La Vague", precision_text: null, source_revision_id: "fiction-r2" },
  ],
  precedences: [
    { id: "e1", universe_id: "fiction", before_anchor_id: "N01",
      after_anchor_id: "N02", status: "current", reason: "L'auteur l'a indiqué" },
    { id: "e2", universe_id: "fiction", before_anchor_id: "N02",
      after_anchor_id: "N03", status: "current", reason: "La scène continue" },
    { id: "old-edge", universe_id: "fiction", before_anchor_id: "N01",
      after_anchor_id: "old", status: "revoked", reason: "Correction ancienne" },
  ],
  narration: [],
};
const empty: M32ConsultationSelection = { leftAnchorId: null, rightAnchorId: null };
function derive(query = "", status: "all" | "current" | "historical" = "all",
  page = 0, selection = empty, data: M32ChronologyProjection | null = invented) {
  return deriveM32Explorer(data, "fiction", selection, query, status, page);
}
function html(data: M32ChronologyProjection | null = invented) {
  return renderToStaticMarkup(createElement(Explorer, {
    scenarioKey: "toy", expectedUniverseId: "fiction", snapshot: data,
  }));
}

describe("M3.2 bounded fictional event explorer, isolated read-only", () => {
  it("sets the visible page size to eight", () => {
    expect(M32_EXPLORER_PAGE_SIZE).toBe(8);
    expect(derive().rows).toHaveLength(8);
  });
  it("counts all original events without rewriting world ordering", () => {
    expect(derive().count).toBe(23);
    expect(derive().pageCount).toBe(3);
    expect(derive().rows[0].id).toBe("N01");
  });
  it("paginates deterministically over stable IDs", () => {
    expect(derive("", "all", 1).rows[0].id).toBe("N09");
    expect(derive("", "all", 2).rows.slice(-1)[0]?.id).toBe("same-name");
  });
  it("clamps the presentation page without discarding selected sources", () => {
    const a = derive("N02", "all", 2, { leftAnchorId: "N01", rightAnchorId: "N03" });
    expect(a.page).toBe(0);
    expect(a.comparison?.relation).toBe("before");
    expect(a.comparison?.witness.map(w => w.precedence_id)).toEqual(["e1", "e2"]);
  });
  it("filters case-insensitively by ID with whitespace normalization", () => {
    expect(derive("  n03  ").rows.map(r => r.id)).toEqual(["N03"]);
  });
  it("searches fictional labels without attempting a calendar sort", () => {
    expect(derive(" vague ").rows.map(r => r.id)).toEqual(["old", "same-name"]);
  });
  it("distinguishes historical from current versions sharing one title", () => {
    expect(derive("vague", "current").rows.map(r => r.id)).toEqual(["same-name"]);
    expect(derive("vague", "historical").rows.map(r => r.id)).toEqual(["old"]);
  });
  it("never returns retired rows in the current-only filter", () => {
    expect(derive("", "current").count).toBe(22);
  });
  it("never returns active rows in historical filter", () => {
    expect(derive("", "historical").count).toBe(1);
  });
  it("reports no match without silently selecting another source", () => {
    expect(derive("missing").count).toBe(0);
    expect(derive("missing").pageCount).toBe(1);
    expect(derive("missing").rows).toEqual([]);
  });
  it("rejects invalid search, enum and page values", () => {
    expect(() => deriveM32Explorer(invented, "fiction", empty, "x".repeat(161), "all", 0)).toThrow();
    expect(() => deriveM32Explorer(invented, "fiction", empty, "", "__proto__" as never, 0)).toThrow();
    expect(() => derive("", "all", -1)).toThrow();
    expect(() => derive("", "all", 0.5)).toThrow();
  });
  it("validates full-world graph before applying a hiding filter", () => {
    const bad = { ...invented, precedences: [...invented.precedences,
      { id: "cycle", universe_id: "fiction", before_anchor_id: "N03",
        after_anchor_id: "N01", status: "current" as const, reason: "contradiction" }],
    };
    expect(() => derive("same-name", "historical", 0, empty, bad)).toThrow();
    expect(html(bad)).toContain("Exploration refusée");
    expect(html(bad)).not.toContain("La Vague");
  });
  it("rejects stale historical selected IDs even when filtered out", () => {
    expect(() => derive("", "current", 0,
      { leftAnchorId: "old", rightAnchorId: null })).toThrow();
  });
  it("preserves original graph/array identities, including retired edges", () => {
    const before = JSON.stringify(invented);
    derive("N03");
    html();
    expect(JSON.stringify(invented)).toBe(before);
  });
  it("renders accessible native search and status select", () => {
    const markup = html();
    expect(markup).toContain('type="search"');
    expect(markup).toContain("Filtrer les événements");
    expect(markup).toContain("Filtre de statut");
    expect(markup).toContain('aria-label="Pagination des événements fictifs"');
  });
  it("distinguishes browsing controls from underlying domain writes", () => {
    const markup = html();
    expect(markup).toContain("Choisir N01 comme premier événement");
    expect(markup).toContain("Choisir N01 comme deuxième événement");
    expect(markup).not.toContain("invoke(");
  });
  it("does not allow choosing a historical row", () => {
    const markup = html();
    expect(markup).not.toContain("Choisir old comme premier événement");
    expect(markup).not.toContain("Choisir old comme deuxième événement");
  });
  it("holds no hidden comparison or fabricated witness until explicit selection", () => {
    expect(derive().comparison).toBeNull();
    const markup = html();
    expect(markup).not.toContain("Chaîne de précédence sélectionnée");
  });
  it("escapes script-like fictional titles in the browser output", () => {
    const bad = { ...invented, anchors: invented.anchors.map(a =>
      a.id === "same-name" ? { ...a, fictional_label: "<script>fake()</script>" } : a),
    };
    const output = html(bad);
    expect(output).not.toContain("<script>fake()");
    expect(output).toContain("&lt;script&gt;fake()");
  });
  it("refuses foreign Universes before rendering filtered assertions", () => {
    expect(() => deriveM32Explorer(invented, "foreign", empty, "", "all", 0)).toThrow();
  });
  it("does not claim an authenticated source or write permission", () => {
    expect(derive().source_kind).toBe("invented_only");
    expect(derive().can_write).toBe(false);
  });
  it("returns no current/event data for explicitly absent snapshot", () => {
    expect(derive("", "all", 0, empty, null).count).toBe(0);
    expect(html(null)).toContain("aucune donnée fournie");
  });

  it("marks the search landmark with a meaningful accessible name", () => {
    const markup = html();
    expect(markup).toContain('role="search"');
    expect(markup).toContain('aria-label="Recherche dans la chronologie fictive"');
  });
  it("identifies the live-filter result as an atomic status", () => {
    const markup = html();
    expect(markup).toContain('aria-label="Résultat du filtrage"');
    expect(markup).toContain('aria-atomic="true"');
  });
  it("announces the two chosen events explicitly when absent", () => {
    const markup = html();
    expect(markup).toContain('aria-label="Événements choisis"');
    expect(markup).toContain("Premier :");
    expect(markup).toContain("non sélectionné");
  });
  it("exposes both choose buttons' pressed state rather than relying on color", () => {
    const markup = html();
    expect(markup).toContain('aria-label="Choisir N01 comme premier événement" aria-pressed="false"');
    expect(markup).toContain('aria-label="Choisir N01 comme deuxième événement" aria-pressed="false"');
  });
  it("keeps structural list and proof landmarks with stable accessible names", () => {
    const markup = html();
    expect(markup).toContain('class="m32-event-list"');
    expect(markup).toContain('aria-label="Événements filtrés"');
    expect(markup).toContain('aria-label="Pagination des événements fictifs"');
  });
  it("never uses a hidden source identity as an accessible selection", () => {
    const markup = html();
    expect(markup).not.toContain('aria-label="Choisir old comme premier événement"');
    expect(markup).not.toContain('aria-label="Choisir old comme deuxième événement"');
    expect(markup).not.toContain('aria-label="Choisir N01 comme premier événement" aria-pressed="true"');
  });
});


describe("M3.2 Stage23 scoped modern pagination decision, invented only", () => {
  it("covers each fictional ID exactly once across all bounded pages even after input reversal", () => {
    const reversed = { ...invented, anchors: [...invented.anchors].reverse() };
    const before = JSON.stringify(reversed);
    const expected = [...Array.from({ length: 21 }, (_, i) =>
      "N" + String(i + 1).padStart(2, "0")), "old", "same-name"];
    const pages = Array.from({ length: 3 }, (_, page) =>
      derive("", "all", page, empty, reversed).rows.map(row => row.id));
    expect(pages.map(rows => rows.length)).toEqual([8, 8, 7]);
    expect(pages.flat()).toEqual(expected);
    expect(new Set(pages.flat()).size).toBe(23);
    expect(JSON.stringify(reversed)).toBe(before);
  });
  it("keeps the modern 512-anchor ceiling and refuses 513 before exposing any page", () => {
    const make = (length: number): M32ChronologyProjection => ({
      ...invented,
      anchors: Array.from({ length }, (_, i) => ({
        ...invented.anchors[0], id: "A" + String(i).padStart(3, "0"),
      })),
      precedences: [], narration: [],
    });
    const bounded = derive("", "all", 63, empty, make(512));
    expect(bounded.count).toBe(512);
    expect(bounded.pageCount).toBe(64);
    expect(bounded.rows.map(row => row.id)).toEqual(
      Array.from({ length: 8 }, (_, i) => "A" + String(504 + i)));
    expect(() => derive("A000", "all", 0, empty, make(513))).toThrow();
    expect(() => derive("", "all", 63, empty, make(513))).toThrow();
  });
  it("keeps a fictional world witness stable across page changes without a cursor", () => {
    const selection = { leftAnchorId: "N01", rightAnchorId: "N03" };
    const first = derive("", "all", 0, selection);
    const last = derive("", "all", 2, selection);
    expect(last.rows.some(row => row.id === "N01")).toBe(false);
    expect(first.comparison?.relation).toBe("before");
    expect(last.comparison).toEqual(first.comparison);
    expect(last.comparison?.witness.map(w => w.precedence_id)).toEqual(["e1", "e2"]);
    expect(last.source_kind).toBe("invented_only");
    expect(last.can_write).toBe(false);
  });
});


describe("M3.2 Stage24 canonical fictional label search, not identity", () => {
  const decomposed = "e\u0301clipse";
  const composed = "Éclipse";
  const nfcData: M32ChronologyProjection = {
    ...invented,
    anchors: invented.anchors.map(a => a.id === "old"
      ? { ...a, fictional_label: decomposed, source_revision_id: "rev-e\u0301" }
      : a.id === "same-name"
        ? { ...a, fictional_label: composed, source_revision_id: "rev-é" }
        : a),
  };
  it("matches a composed query against a decomposed fictional label without rewriting it", () => {
    const before = JSON.stringify(nfcData);
    const result = derive("ÉCLIPSE", "historical", 0, empty, nfcData);
    expect(result.rows.map(r => [r.id, r.label])).toEqual([["old", decomposed]]);
    expect(JSON.stringify(nfcData)).toBe(before);
  });
  it("matches a decomposed query against a composed fictional label case-insensitively", () => {
    const result = derive("  e\u0301CLIPSE  ", "current", 0, empty, nfcData);
    expect(result.rows.map(r => [r.id, r.label])).toEqual([["same-name", composed]]);
    expect(derive("éclipse", "all", 0, empty, nfcData).rows.map(r => r.id))
      .toEqual(["old", "same-name"]);
  });
  it("does not strip accents or apply compatibility folding in fictional label search", () => {
    expect(derive("eclipse", "all", 0, empty, nfcData).count).toBe(0);
    const ligatureData = { ...nfcData, anchors: nfcData.anchors.map(a =>
      a.id === "old" ? { ...a, fictional_label: "o\uFB03ce" } : a) };
    expect(derive("office", "all", 0, empty, ligatureData).count).toBe(0);
    expect(derive("o\uFB03ce", "all", 0, empty, ligatureData).rows.map(r => r.id))
      .toEqual(["old"]);
  });
  it("keeps canonical-equivalent anchor IDs distinct in the ID search and exact selections", () => {
    const data: M32ChronologyProjection = {
      ...invented, anchors: [
        { ...invented.anchors[0], id: "clé" },
        { ...invented.anchors[0], id: "cle\u0301" },
      ], precedences: [], narration: [],
    };
    expect(derive("clé", "all", 0, empty, data).rows.map(r => r.id)).toEqual(["clé"]);
    expect(derive("cle\u0301", "all", 0, empty, data).rows.map(r => r.id))
      .toEqual(["cle\u0301"]);
    expect(derive("", "all", 0, { leftAnchorId: "clé", rightAnchorId: "cle\u0301" }, data)
      .comparison?.relation).toBe("incomparable");
  });
  it("keeps exact revision IDs and historical status independent of canonical label search", () => {
    const search = (status: "all" | "historical" | "current", revision: string) =>
      deriveM32Explorer(nfcData, "fiction", empty, "ÉCLIPSE", status, 0, revision);
    expect(search("historical", "rev-e\u0301").rows.map(r => r.id)).toEqual(["old"]);
    expect(search("historical", "rev-é").count).toBe(0);
    expect(search("current", "rev-é").rows.map(r => r.id)).toEqual(["same-name"]);
    expect(search("all", "rev-e\u0301").rows[0].revision).toBe("rev-e\u0301");
  });
  it("keeps full graph refusal and the selected witness independent of canonical label search", () => {
    const selected = { leftAnchorId: "N01", rightAnchorId: "N03" };
    const filtered = derive("ÉCLIPSE", "historical", 0, selected, nfcData);
    expect(filtered.rows.map(r => r.id)).toEqual(["old"]);
    expect(filtered.comparison?.witness.map(w => w.precedence_id)).toEqual(["e1", "e2"]);
    const foreign = { ...nfcData, anchors: [...nfcData.anchors,
      { ...nfcData.anchors[0], id: "foreign", universe_id: "other" }] };
    expect(() => derive("ÉCLIPSE", "historical", 0, selected, foreign)).toThrow();
    expect(filtered.can_write).toBe(false);
  });
});


describe("M3.2 Stage24 fictional time-kind filter", () => {
  const mixed: M32ChronologyProjection = {
    ...invented,
    anchors: invented.anchors.map(a => a.id === "N01"
      ? { ...a, time_kind: "relative" as const }
      : a.id === "N02"
        ? { ...a, time_kind: "approximate" as const, calendar_name: "Fiction",
            precision_text: "saison", fictional_label: "e\u0301clipse", source_revision_id: "r1" }
        : a.id === "old"
          ? { ...a, fictional_label: "Éclipse", source_revision_id: "r1" }
          : a),
  };
  const filter = (kinds: Parameters<typeof deriveM32Explorer>[7],
    data = mixed, selection = empty, query = "", status: "all" | "current" | "historical" = "all",
    revision = "", page = 0) =>
      deriveM32Explorer(data, "fiction", selection, query, status, page, revision, kinds);
  it("defaults to all four fictional time kinds without altering existing pages", () => {
    expect(filter(undefined)).toEqual(filter(["exact", "approximate", "relative", "unknown"]));
    expect(filter(undefined).count).toBe(23);
  });
  it("filters multiple time kinds in deterministic ID order", () => {
    expect(filter(["exact", "approximate"]).rows.map(r => r.id))
      .toEqual(["N02", "old", "same-name"]);
    expect(filter(["approximate", "exact"]).rows.map(r => r.id))
      .toEqual(["N02", "old", "same-name"]);
    expect(filter(["relative"]).rows.map(r => r.id)).toEqual(["N01"]);
    expect(filter(["unknown"]).count).toBe(19);
  });
  it("treats an empty time-kind selection as no rows while preserving the witness", () => {
    const selection = { leftAnchorId: "N01", rightAnchorId: "N03" };
    const result = filter([], mixed, selection, "", "all", "", 4);
    expect(result.rows).toEqual([]);
    expect(result.count).toBe(0);
    expect(result.page).toBe(0);
    expect(result.comparison?.witness.map(w => w.precedence_id)).toEqual(["e1", "e2"]);
    expect(result.status_counts.total).toBe(23);
    expect(result.can_write).toBe(false);
  });
  it("intersects time kind with status revision and canonical label search", () => {
    expect(filter(["approximate"], mixed, empty, "ÉCLIPSE", "current", "r1").rows.map(r => r.id))
      .toEqual(["N02"]);
    expect(filter(["exact"], mixed, empty, "e\u0301clipse", "historical", "r1").rows.map(r => r.id))
      .toEqual(["old"]);
    expect(filter(["exact"], mixed, empty, "ÉCLIPSE", "current", "r1").count).toBe(0);
  });
  it("refuses invalid duplicate sparse and oversized time-kind filters", () => {
    for (const bad of [null, "exact", ["__proto__"], ["exact", "exact"],
      Array(1), ["exact", "approximate", "relative", "unknown", "exact"]]) {
      expect(() => filter(bad as never)).toThrow();
    }
  });
  it("refuses a hidden foreign Universe and preserves the original graph", () => {
    const before = JSON.stringify(mixed);
    const requested = Object.freeze(["exact", "relative"] as const);
    filter(requested);
    expect(JSON.stringify(mixed)).toBe(before);
    expect(requested).toEqual(["exact", "relative"]);
    const foreign = { ...mixed, anchors: [...mixed.anchors,
      { ...mixed.anchors[0], id: "foreign", universe_id: "other" }] };
    expect(() => filter([], foreign)).toThrow();
  });
  it("renders four accessible checked time-kind controls", () => {
    const markup = html(mixed);
    expect(markup).toContain("<legend>Types temporels fictifs</legend>");
    expect(markup.match(/type="checkbox"/g)).toHaveLength(4);
    for (const label of ["Date fictive exacte", "Période approximative", "Position relative", "Date inconnue"]) {
      expect(markup).toContain(label);
    }
    expect(markup.match(/checked=""/g)).toHaveLength(4);
  });
});


describe("M3.2 Stage24 fictional approximate precision search", () => {
  const raw = "tre\u0300s vague";
  const sample: M32ChronologyProjection = {
    ...invented,
    anchors: invented.anchors.map(a => a.id === "N02"
      ? { ...a, time_kind: "approximate" as const, calendar_name: "Calendrier secret",
          fictional_label: null, precision_text: raw, source_revision_id: "rev-précision" }
      : a.id === "old"
        ? { ...a, time_kind: "approximate" as const, fictional_label: null,
            precision_text: "Très vague", source_revision_id: "rev-historique" }
        : a),
  };
  const search = (query: string, data = sample, selection = empty,
    status: "all" | "current" | "historical" = "all", revision = "",
    kinds: Parameters<typeof deriveM32Explorer>[7] = ["approximate"]) =>
      deriveM32Explorer(data, "fiction", selection, query, status, 0, revision, kinds);
  it("finds canonical approximate precision in both Unicode representations", () => {
    for (const q of ["TRÈS", "tre\u0300s"]) {
      expect(search(q).rows.map(r => r.id)).toEqual(["N02", "old"]);
    }
  });
  it("preserves literal precision and refuses accent stripping", () => {
    const before = JSON.stringify(sample);
    expect(search("très").rows.map(r => r.precision)).toEqual([raw, "Très vague"]);
    expect(search("tres").count).toBe(0);
    expect(JSON.stringify(sample)).toBe(before);
  });
  it("intersects precision search with status time kind and exact revision", () => {
    expect(search("TRÈS", sample, empty, "current", "rev-précision").rows.map(r => r.id))
      .toEqual(["N02"]);
    expect(search("TRÈS", sample, empty, "historical", "rev-historique").rows.map(r => r.id))
      .toEqual(["old"]);
    expect(search("TRÈS", sample, empty, "current", "rev-Précision").count).toBe(0);
    expect(search("TRÈS", sample, empty, "all", "", ["exact"]).count).toBe(0);
  });
  it("does not search calendars revisions or inferred dates as precision", () => {
    for (const q of ["Calendrier secret", "rev-précision", "2026-01-01"]) {
      expect(search(q).count).toBe(0);
    }
    expect(search("N02").rows.map(r => r.id)).toEqual(["N02"]);
  });
  it("keeps the active witness and global refusal when precision hides anchors", () => {
    const selected = { leftAnchorId: "N01", rightAnchorId: "N03" };
    const filtered = search("TRÈS", sample, selected);
    expect(filtered.comparison?.witness.map(w => w.precedence_id)).toEqual(["e1", "e2"]);
    const foreign = { ...sample, anchors: [...sample.anchors,
      { ...sample.anchors[0], id: "foreign", universe_id: "other" }] };
    expect(() => search("TRÈS", foreign, selected)).toThrow();
    expect(filtered.can_write).toBe(false);
  });
  it("renders original approximate precision as escaped text", () => {
    const hostile = { ...sample, anchors: sample.anchors.map(a => a.id === "N02"
      ? { ...a, precision_text: "<script>fiction</script>" } : a) };
    const markup = html(hostile);
    expect(markup).toContain("précision : &lt;script&gt;fiction&lt;/script&gt;");
    expect(markup).not.toContain("<script>fiction</script>");
    expect(search("fiction", hostile).rows[0].precision).toBe("<script>fiction</script>");
  });
});


describe("M3.2 Stage24 fictional status sets", () => {
  const historical = invented.anchors.find(a => a.id === "old")!;
  const sample: M32ChronologyProjection = {
    ...invented,
    anchors: [...invented.anchors, { ...historical, id: "withdrawn", status: "revoked" }],
  };
  const filter = (statuses: Parameters<typeof deriveM32Explorer>[4], data = sample,
    selection = empty, query = "", revision = "", kinds: Parameters<typeof deriveM32Explorer>[7] = undefined,
    page = 0) => deriveM32Explorer(data, "fiction", selection, query, statuses, page, revision, kinds);
  it("supports all status subsets without conflating historical subtypes", () => {
    expect(filter(["revoked", "superseded"]).rows.map(r => r.id)).toEqual(["old", "withdrawn"]);
    expect(filter(["superseded", "revoked"])).toEqual(filter("historical"));
    expect(filter("current-or-revoked").count).toBe(23);
    expect(filter("current-or-superseded").count).toBe(23);
    expect(filter("revoked").rows.map(r => r.id)).toEqual(["withdrawn"]);
    expect(filter("superseded").rows.map(r => r.id)).toEqual(["old"]);
    expect(filter("all").count).toBe(24);
    expect(filter(["current", "revoked", "superseded"])).toEqual(filter("all"));
    expect(filter("current")).toEqual(filter(["current"]));
  });
  it("intersects status sets with text revision and time kind", () => {
    expect(filter(["current", "revoked"], sample, empty, "vague", "", ["exact"]).rows.map(r => r.id))
      .toEqual(["same-name", "withdrawn"]);
    expect(filter(["current", "revoked"], sample, empty, "vague", "fiction-r1", ["exact"]).rows.map(r => r.id))
      .toEqual(["withdrawn"]);
    expect(filter(["revoked"], sample, empty, "vague", "fiction-r1", ["unknown"]).count).toBe(0);
  });
  it("preserves witness and counts even when no status is selected", () => {
    const selection = { leftAnchorId: "N01", rightAnchorId: "N03" };
    const result = filter([], sample, selection, "", "", undefined, 7);
    expect(result).toEqual(filter("none", sample, selection, "", "", undefined, 7));
    expect(result.rows).toEqual([]);
    expect(result.page).toBe(0);
    expect(result.status_counts).toEqual({ current: 22, revoked: 1, superseded: 1, total: 24 });
    expect(result.comparison?.witness.map(w => w.precedence_id)).toEqual(["e1", "e2"]);
    expect(result.can_write).toBe(false);
  });
  it("rejects invalid duplicate sparse and oversized status sets", () => {
    for (const bad of [null, "__proto__", ["all"], ["active"], ["current", "current"],
      Array(1), ["current", "revoked", "superseded", "current"]]) {
      expect(() => filter(bad as never)).toThrow();
    }
  });
  it("validates the full graph before filtering and does not mutate input", () => {
    const before = JSON.stringify(sample);
    const requested = Object.freeze(["revoked", "current"] as const);
    filter(requested);
    expect(JSON.stringify(sample)).toBe(before);
    expect(requested).toEqual(["revoked", "current"]);
    const foreign = { ...sample, anchors: [...sample.anchors,
      { ...sample.anchors[0], id: "foreign", universe_id: "other" }] };
    expect(() => filter([], foreign)).toThrow();
  });
  it("exposes the missing status combinations through the existing accessible selector", () => {
    const markup = html(sample);
    for (const value of ["current-or-revoked", "current-or-superseded", "none"]) {
      expect(markup).toContain('value="' + value + '"');
    }
    expect(markup).toContain("Filtre de statut");
  });
});


describe("M3.2 Stage24 exact fictional calendar display name", () => {
  const sample: M32ChronologyProjection = {
    ...invented,
    anchors: invented.anchors.map(a => a.id === "old"
      ? { ...a, calendar_name: "Époque" }
      : a.id === "same-name"
        ? { ...a, calendar_name: "E\u0301poque" }
        : a.id === "N02"
          ? { ...a, time_kind: "approximate" as const, calendar_name: "Époque",
              precision_text: "saison", source_revision_id: "fiction-r1" }
          : a),
  };
  const filter = (name = "", data = sample, selection = empty, query = "",
    status: Parameters<typeof deriveM32Explorer>[4] = "all", revision = "",
    kinds: Parameters<typeof deriveM32Explorer>[7] = undefined, page = 0) =>
      deriveM32Explorer(data, "fiction", selection, query, status, page, revision, kinds, name);
  it("matches exact calendar display names without normalization or case folding", () => {
    expect(filter("Époque").rows.map(r => r.id)).toEqual(["N02", "old"]);
    expect(filter("E\u0301poque").rows.map(r => r.id)).toEqual(["same-name"]);
    for (const name of ["époque", "Épo", " Époque"]) expect(filter(name).count).toBe(0);
  });
  it("keeps all calendars and uncalendared anchors in the default view", () => {
    expect(filter().count).toBe(23);
    expect(filter().calendar_names).toEqual(["E\u0301poque", "Époque"]);
    expect(filter("unknown").count).toBe(0);
    expect(filter("Époque").rows.map(r => r.calendar_name)).toEqual(["Époque", "Époque"]);
  });
  it("intersects calendar name with status revision time kind and search", () => {
    expect(filter("Époque", sample, empty, "saison", "current", "fiction-r1", ["approximate"]).rows.map(r => r.id))
      .toEqual(["N02"]);
    expect(filter("Époque", sample, empty, "vague", "historical", "fiction-r1", ["exact"]).rows.map(r => r.id))
      .toEqual(["old"]);
    expect(filter("Époque", sample, empty, "Époque").count).toBe(0);
  });
  it("preserves witnesses global counts and full graph refusal when calendar hides anchors", () => {
    const selection = { leftAnchorId: "N01", rightAnchorId: "N03" };
    const before = JSON.stringify(sample);
    const result = filter("absent", sample, selection, "", "all", "", undefined, 7);
    expect(result.page).toBe(0);
    expect(result.rows).toEqual([]);
    expect(result.status_counts.total).toBe(23);
    expect(result.comparison?.witness.map(w => w.precedence_id)).toEqual(["e1", "e2"]);
    expect(result.can_write).toBe(false);
    expect(JSON.stringify(sample)).toBe(before);
    const foreign = { ...sample, anchors: [...sample.anchors,
      { ...sample.anchors[0], id: "foreign", universe_id: "other" }] };
    expect(() => filter("absent", foreign, selection)).toThrow();
  });
  it("refuses malformed calendar filter values without claiming calendar identity", () => {
    for (const bad of [null, 1, {}, " ", "x".repeat(257), "\uD800"]) {
      expect(() => filter(bad as never)).toThrow();
    }
  });
  it("renders escaped exact calendar names with an explicitly nonauthoritative selector", () => {
    const hostile = { ...sample, anchors: sample.anchors.map(a => a.id === "N02"
      ? { ...a, calendar_name: "<script>fiction</script>" } : a) };
    const markup = html(hostile);
    expect(markup).toContain("Nom exact du calendrier fictif");
    expect(markup).toContain("aucune identité de calendrier authentifiée");
    expect(markup).toContain("&lt;script&gt;fiction&lt;/script&gt;");
    expect(markup).not.toContain("<script>fiction</script>");
    expect(filter("<script>fiction</script>", hostile).rows[0].id).toBe("N02");
  });
});


describe("M3.2 Stage24 distinct fictional approximate window text", () => {
  const sample: M32ChronologyProjection = {
    ...invented,
    anchors: invented.anchors.map(a => a.id === "N02"
      ? { ...a, time_kind: "approximate" as const, calendar_name: "Fiction",
          window_start_text: "de\u0301but", window_end_text: "e\u0301te\u0301",
          precision_text: "tre\u0300s vague", source_revision_id: "fiction-r1" }
      : a.id === "old"
        ? { ...a, time_kind: "approximate" as const, window_start_text: "début",
            precision_text: "saison" }
        : a),
  };
  it("searches start end and precision independently using NFC", () => {
    expect(derive("DÉBUT", "all", 0, empty, sample).rows.map(r => r.id)).toEqual(["N02", "old"]);
    for (const term of ["ÉTÉ", "TRÈS"]) {
      expect(derive(term, "all", 0, empty, sample).rows.map(r => r.id)).toEqual(["N02"]);
    }
    expect(derive("ete", "all", 0, empty, sample).count).toBe(0);
  });
  it("preserves raw distinct text and missing bounds without inferred dates", () => {
    const rows = derive("début", "all", 0, empty, sample).rows;
    expect(rows[0]).toMatchObject({window_start_text:"de\u0301but", window_end_text:"e\u0301te\u0301", precision:"tre\u0300s vague"});
    expect(rows[1]).toMatchObject({window_start_text:"début", window_end_text:null, precision:"saison"});
    expect(derive("N01").rows[0]).toMatchObject({window_start_text:null,window_end_text:null});
  });
  it("combines window search with exact calendar revision status and kind", () => {
    expect(deriveM32Explorer(sample,"fiction",empty,"début","current",0,"fiction-r1",["approximate"],"Fiction").rows.map(r=>r.id)).toEqual(["N02"]);
    expect(deriveM32Explorer(sample,"fiction",empty,"début","historical",0,"fiction-r1",["approximate"],"Fiction").rows.map(r=>r.id)).toEqual(["old"]);
    expect(deriveM32Explorer(sample,"fiction",empty,"début","all",0,"",["exact"],"Fiction").count).toBe(0);
  });
  it("preserves witnesses and source text without ordering textual bounds", () => {
    const before = JSON.stringify(sample);
    const selection = {leftAnchorId:"N01",rightAnchorId:"N03"};
    const result = derive("été","all",9,selection,sample);
    expect(result.page).toBe(0);
    expect(result.comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1","e2"]);
    expect(result.status_counts.total).toBe(23);
    expect(JSON.stringify(sample)).toBe(before);
    const reversed = {...sample,anchors:sample.anchors.map(a=>a.id==="N02"?{...a,window_start_text:"z",window_end_text:"a"}:a)};
    expect(derive("z","all",0,selection,reversed).rows[0].window_end_text).toBe("a");
  });
  it("rejects malformed or inapplicable bounds before filtering the graph", () => {
    for (const patch of [{window_start_text:" "},{window_start_text:123},{window_start_text:"x".repeat(513)},{window_end_text:"\uD800"},{window_start_text:null}]) {
      const bad = {...sample,anchors:sample.anchors.map(a=>a.id==="N02"?{...a,...patch}:a)} as M32ChronologyProjection;
      expect(()=>derive("absent","all",0,empty,bad)).toThrow();
    }
    const bad = {...sample,anchors:sample.anchors.map(a=>a.id==="N01"?{...a,window_start_text:"début"}:a)};
    expect(()=>derive("absent","all",0,empty,bad)).toThrow();
  });
  it("renders escaped start and end separately from precision", () => {
    const data = {...sample,anchors:sample.anchors.map(a=>a.id==="N02"?{...a,window_start_text:"<script>start</script>",window_end_text:"<b>end</b>"}:a)};
    const markup = html(data);
    expect(markup).toContain("début déclaré : &lt;script&gt;start&lt;/script&gt;");
    expect(markup).toContain("fin déclarée : &lt;b&gt;end&lt;/b&gt;");
    expect(markup).not.toContain("<script>start</script>");
  });
});


describe("M3.2 Stage24 explicit fictional calendar identities", () => {
  const sample: M32ChronologyProjection = {
    ...invented,
    anchors: invented.anchors.map(a => a.id === "old"
      ? {...a, calendar_id:"C-é"}
      : a.id === "same-name"
        ? {...a, calendar_id:"C-e\u0301"}
        : a.id === "N02"
          ? {...a, time_kind:"approximate" as const, calendar_name:"Renamed", calendar_id:"C-é",
              precision_text:"saison", window_start_text:"début", source_revision_id:"fiction-r1"}
          : a.id === "N04"
            ? {...a,time_kind:"exact" as const,calendar_name:"Fiction",fictional_label:"jour"}
            : a),
  };
  const filter = (id = "", data = sample, selection = empty, query = "",
    status: Parameters<typeof deriveM32Explorer>[4] = "all", revision = "",
    kinds: Parameters<typeof deriveM32Explorer>[7] = undefined, name = "", page = 0) =>
      deriveM32Explorer(data,"fiction",selection,query,status,page,revision,kinds,name,id);
  it("distinguishes homonymous calendars and canonical Unicode identities exactly", () => {
    expect(filter("C-é").rows.map(r=>r.id)).toEqual(["N02","old"]);
    expect(filter("C-e\u0301").rows.map(r=>r.id)).toEqual(["same-name"]);
    for (const id of ["c-é","C-"," C-é"]) expect(filter(id).count).toBe(0);
  });
  it("never derives an identity from a display name or missing source identity", () => {
    expect(filter().count).toBe(23);
    expect(filter().calendar_ids).toEqual(["C-e\u0301","C-é"]);
    expect(filter("Fiction").count).toBe(0);
    expect(filter("",sample,empty,"N04").rows[0].calendar_id).toBeNull();
    expect(filter("",sample,empty,"C-é").count).toBe(0);
  });
  it("intersects exact identity with name revision status kind and window text", () => {
    expect(filter("C-é",sample,empty,"début","current","fiction-r1",["approximate"],"Renamed").rows.map(r=>r.id)).toEqual(["N02"]);
    expect(filter("C-é",sample,empty,"vague","historical","fiction-r1",["exact"],"Fiction").rows.map(r=>r.id)).toEqual(["old"]);
    expect(filter("C-e\u0301",sample,empty,"","all","",undefined,"Renamed").count).toBe(0);
  });
  it("preserves witness counts and validates even hidden anchors", () => {
    const selection = {leftAnchorId:"N01",rightAnchorId:"N03"};
    const before = JSON.stringify(sample);
    const result = filter("absent",sample,selection,"","all","",undefined,"",9);
    expect(result.rows).toEqual([]);
    expect(result.page).toBe(0);
    expect(result.comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1","e2"]);
    expect(result.status_counts.total).toBe(23);
    expect(JSON.stringify(sample)).toBe(before);
    const bad = {...sample,anchors:sample.anchors.map(a=>a.id==="N01"?{...a,calendar_id:"C-é"}:a)};
    expect(()=>filter("absent",bad)).toThrow();
  });
  it("rejects malformed declared identities and filter values", () => {
    for (const id of [""," ","x".repeat(257),"\uD800",123,{}]) {
      const bad = {...sample,anchors:sample.anchors.map(a=>a.id==="old"?{...a,calendar_id:id}:a)} as M32ChronologyProjection;
      expect(()=>filter("absent",bad)).toThrow();
      if(id!=="") expect(()=>filter(id as never)).toThrow();
    }
  });
  it("renders escaped explicit identities separately from names", () => {
    const hostile = {...sample,anchors:sample.anchors.map(a=>a.id==="N02"?{...a,calendar_id:"<script>id</script>"}:a)};
    const markup=html(hostile);
    expect(markup).toContain("Identifiant exact du calendrier fictif");
    expect(markup).toContain("&lt;script&gt;id&lt;/script&gt;");
    expect(markup).not.toContain("<script>id</script>");
    expect(filter("<script>id</script>",hostile).rows[0].id).toBe("N02");
  });
});


describe("M3.2 Stage24 modern bounded literal query validation", () => {
  it("rejects non-string and malformed UTF-16 search queries", () => {
    for (const query of [null, 12, {}, "\uD800", "\uDC00", "N01\uD800", "\uD800a\uDC00"]) {
      expect(() => deriveM32Explorer(invented,"fiction",empty,query as never,"all",0)).toThrow();
    }
  });
  it("accepts modern UTF-16 length boundary without truncation", () => {
    expect(derive("x".repeat(160)).count).toBe(0);
    expect(derive("😀".repeat(80)).count).toBe(0);
    expect(() => derive("x".repeat(161))).toThrow();
    expect(() => derive("😀".repeat(80)+"x")).toThrow();
  });
  it("keeps empty and whitespace-only queries as explicit presentation reset", () => {
    expect(derive("").count).toBe(23);
    expect(derive(" ".repeat(160)).count).toBe(23);
    expect(derive(" \t ").rows).toEqual(derive("").rows);
    expect(() => derive(" ".repeat(161))).toThrow();
  });
  it("preserves literal search without interpreting dates or regex", () => {
    const sample={...invented,anchors:invented.anchors.map(a=>a.id==="old"?{...a,fictional_label:"jour [01] 12/03"}:a)};
    expect(derive("[01]","all",0,empty,sample).rows.map(r=>r.id)).toEqual(["old"]);
    expect(derive(".*","all",0,empty,sample).count).toBe(0);
    expect(derive("03/12","all",0,empty,sample).count).toBe(0);
  });
  it("keeps valid supplementary Unicode searchable with NFC labels", () => {
    const sample={...invented,anchors:invented.anchors.map(a=>a.id==="old"?{...a,fictional_label:"😀 Café"}:a)};
    expect(derive("😀 Cafe\u0301","all",0,empty,sample).rows.map(r=>r.id)).toEqual(["old"]);
    expect(derive("😀","all",0,empty,sample).rows.map(r=>r.id)).toEqual(["old"]);
    expect(derive("cafe","all",0,empty,sample).count).toBe(0);
  });
  it("preserves witness and full-world veto under valid query boundaries", () => {
    const selection={leftAnchorId:"N01",rightAnchorId:"N03"};
    const original=JSON.stringify(invented);
    expect(derive("x".repeat(160),"all",2,selection).comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1","e2"]);
    const bad={...invented,precedences:[...invented.precedences,{id:"cycle",universe_id:"fiction",before_anchor_id:"N03",after_anchor_id:"N01",status:"current" as const,reason:"contradiction"}]};
    expect(()=>derive("x".repeat(160),"all",0,selection,bad)).toThrow();
    expect(JSON.stringify(invented)).toBe(original);
  });
});


describe("M3.2 Stage24 modern numeric page reconciliation", () => {
  it("covers filtered pages forwards and backwards without overlap", () => {
    const page=(i:number)=>deriveM32Explorer(invented,"fiction",empty,"","all",i,"",["unknown"]);
    const forward=[0,1,2].flatMap(i=>page(i).rows.map(r=>r.id));
    const backward=[2,1,0].flatMap(i=>page(i).rows.map(r=>r.id));
    expect(forward).toEqual(Array.from({length:21},(_,i)=>"N"+String(i+1).padStart(2,"0")));
    expect(backward).toEqual([...forward.slice(16),...forward.slice(8,16),...forward.slice(0,8)]);
    expect(new Set(backward).size).toBe(21);
    expect(page(2).pageCount).toBe(3);
  });
  it("rederives numeric pages after filter changes without a cursor", () => {
    const selection={leftAnchorId:"N01",rightAnchorId:"N03"};
    const initial=derive("","all",2,selection);
    const changed=derive("N0","all",initial.page,selection);
    expect(changed.page).toBe(1);
    expect(changed.rows.map(r=>r.id)).toEqual(["N09"]);
    expect(changed.count).toBe(9);
    expect(changed.comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1","e2"]);
    expect(derive("N0","all",0,selection).rows.map(r=>r.id)).toEqual(Array.from({length:8},(_,i)=>"N0"+(i+1)));
  });
  it("rederives and clamps pages against the supplied changed fictional snapshot", () => {
    const selection={leftAnchorId:"N01",rightAnchorId:"N03"};
    const original=JSON.stringify(invented);
    const initial=derive("","all",2,selection);
    const changed={...invented,anchors:invented.anchors.filter(a=>!/^N(?:09|1[0-9]|2[01])$/.test(a.id))};
    const next=derive("","all",initial.page,selection,changed);
    expect(next.page).toBe(1);
    expect(next.count).toBe(10);
    expect(next.rows.map(r=>r.id)).toEqual(["old","same-name"]);
    expect(next.comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1","e2"]);
    expect(JSON.stringify(invented)).toBe(original);
  });
  it("rejects nonnumeric cursor-like and unsafe page requests", () => {
    for(const value of [true,false,null,"0","cursor",{},[],NaN,Infinity,-1,0.5,Number.MAX_SAFE_INTEGER+1]) {
      expect(()=>deriveM32Explorer(invented,"fiction",empty,"","all",value as never)).toThrow();
    }
    expect(derive("","all",Number.MAX_SAFE_INTEGER).page).toBe(2);
    expect(M32_EXPLORER_PAGE_SIZE).toBe(8);
  });
  it("keeps canonical-equivalent queries on the same presentation page", () => {
    const sample={...invented,anchors:invented.anchors.map(a=>a.id==="old"?{...a,fictional_label:"étoile"}:a.id==="same-name"?{...a,fictional_label:"e\u0301cho"}:a)};
    const a=derive("é","all",4,empty,sample);
    const b=derive("e\u0301","all",4,empty,sample);
    expect(a.rows.map(r=>r.id)).toEqual(["old","same-name"]);
    expect(a).toEqual(b);
    expect(a.page).toBe(0);
  });
  it("refuses foreign or stale selections even on a clamped page", () => {
    const changed={...invented,anchors:invented.anchors.filter(a=>a.id!=="N04")};
    expect(()=>derive("absent","all",999,{leftAnchorId:"N04",rightAnchorId:null},changed)).toThrow();
    expect(()=>deriveM32Explorer(changed,"foreign",empty,"absent","all",999)).toThrow();
    expect(derive("absent","all",999,empty,changed).rows).toEqual([]);
    expect(derive("absent","all",999,empty,changed).page).toBe(0);
  });
});


describe("M3.2 Stage24 modern lowercase versus historical casefold decision", () => {
  const sample: M32ChronologyProjection = {
    ...invented,
    anchors: invented.anchors.map(a => a.id === "old"
      ? {...a, fictional_label:"Straße", calendar_id:"C-ß", source_revision_id:"r-ß"}
      : a.id === "same-name"
        ? {...a, fictional_label:"STRASSE", calendar_id:"C-ss", source_revision_id:"r-ss"}
        : a.id === "N02"
          ? {...a, time_kind:"approximate" as const, calendar_name:"Fiction", fictional_label:null,
              precision_text:"Maß", window_start_text:"ﬃ", window_end_text:"τέλος"}
          : a.id === "N04"
            ? {...a,time_kind:"exact" as const,calendar_name:"Fiction",fictional_label:"ﬃ ς"}
            : a.id === "N05"
              ? {...a,time_kind:"exact" as const,calendar_name:"Fiction",fictional_label:"ffi σ"}
              : a),
  };
  const search=(q:string,data=sample)=>derive(q,"all",0,empty,data);
  it("distinguishes sharp s from expanded ss in fictional labels", () => {
    expect(search("Straße").rows.map(r=>r.id)).toEqual(["old"]);
    expect(search("STRAẞE").rows.map(r=>r.id)).toEqual(["old"]);
    expect(search("strasse").rows.map(r=>r.id)).toEqual(["same-name"]);
  });
  it("does not apply compatibility ligature folding", () => {
    expect(search("ﬃ").rows.map(r=>r.id)).toEqual(["N02","N04"]);
    expect(search("FFI").rows.map(r=>r.id)).toEqual(["N05"]);
  });
  it("distinguishes final sigma from ordinary sigma in literal labels", () => {
    expect(search("ς").rows.map(r=>r.id)).toEqual(["N02","N04"]);
    expect(search("σ").rows.map(r=>r.id)).toEqual(["N05"]);
  });
  it("keeps approximate window and precision matching on the modern literal contract", () => {
    expect(search("MAẞ").rows.map(r=>r.id)).toEqual(["N02"]);
    expect(search("mass").count).toBe(0);
    expect(search("τε\u0301λος").rows.map(r=>r.id)).toEqual(["N02"]);
    expect(search("τέλοσ").count).toBe(0);
    expect(search("ﬃ").rows[0].window_start_text).toBe("ﬃ");
  });
  it("keeps calendar and revision identity filters exact despite label search", () => {
    const filter=(q:string,revision:string,calendar:string)=>deriveM32Explorer(sample,"fiction",empty,q,"all",0,revision,undefined,"",calendar);
    expect(filter("Straße","r-ß","C-ß").rows.map(r=>r.id)).toEqual(["old"]);
    expect(filter("STRASSE","r-ss","C-ss").rows.map(r=>r.id)).toEqual(["same-name"]);
    expect(filter("Straße","r-ss","C-ß").count).toBe(0);
    expect(filter("Straße","r-ß","C-ss").count).toBe(0);
    expect(filter("Straße","r-ẞ","C-ß").count).toBe(0);
  });
  it("preserves raw text witnesses and full-graph refusal under divergent Unicode queries", () => {
    const original=JSON.stringify(sample);
    const selection={leftAnchorId:"N01",rightAnchorId:"N03"};
    const view=derive("mass","all",0,selection,sample);
    expect(view.count).toBe(0);
    expect(view.comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1","e2"]);
    expect(search("Straße").rows[0].label).toBe("Straße");
    const foreign={...sample,anchors:[...sample.anchors,{...sample.anchors[0],id:"foreign",universe_id:"other"}]};
    expect(()=>derive("mass","all",0,selection,foreign)).toThrow();
    expect(JSON.stringify(sample)).toBe(original);
  });
});


describe("M3.2 Stage24 consolidated modern boundary contract", () => {
  it("distinguishes empty fictional universe from absence and mismatched input", () => {
    const blank={...invented,anchors:[],precedences:[]};
    const noFixture=derive("", "all", 0, empty, null);
    expect(noFixture.rows).toEqual([]);
    expect(html(null)).toContain("aucune donnée fournie");
    expect(derive("", "all", 0, empty, blank).count).toBe(0);
    expect(html(blank)).toContain("Aucun événement fictif ne correspond au filtre");
    expect(()=>deriveM32Explorer(blank,"other",empty,"","all",0)).toThrow();
    expect(()=>deriveM32Explorer(invented,"other",empty,"","all",0)).toThrow();
  });
  it("rejects malformed snapshots universe identities and filter objects", () => {
    for(const bad of [[],{},undefined,123,"fixture"]) {
      expect(()=>deriveM32Explorer(bad as never,"fiction",empty,"","all",0)).toThrow();
    }
    for(const u of [""," ","\uD800",null]) {
      expect(()=>deriveM32Explorer(invented,u as never,empty,"","all",0)).toThrow();
    }
    expect(()=>deriveM32Explorer(invented,"fiction",empty,{editing:true} as never,"all",0)).toThrow();
    expect(()=>deriveM32Explorer(invented,"fiction",empty,"",{editing:true} as never,0)).toThrow();
    expect(()=>deriveM32Explorer(invented,"fiction",empty,"","all",0,"",{editing:true} as never)).toThrow();
  });
  it("rederives deterministic read-only views without mutating supplied fixtures", () => {
    const before=JSON.stringify(invented);
    const selection={leftAnchorId:"N01",rightAnchorId:"N03"};
    const a=derive("vague","historical",0,selection);
    const b=derive("vague","historical",0,selection);
    expect(a).toEqual(b);
    expect(a).not.toBe(b);
    expect(a.rows).not.toBe(b.rows);
    expect(a.source_kind).toBe("invented_only");
    expect(a.can_write).toBe(false);
    expect(a.rows.map(r=>r.id)).toEqual(["old"]);
    expect(a.comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1","e2"]);
    expect(JSON.stringify(invented)).toBe(before);
  });
});


describe("M3.2 Stage25 modern explicit comparison boundary", () => {
  const sample: M32ChronologyProjection = {
    ...invented,
    anchors: invented.anchors.map(a => a.id === "N01"
      ? {...a, time_kind:"exact" as const, calendar_name:"Bell", fictional_label:"Tenth Bell"}
      : a.id === "N02"
        ? {...a, time_kind:"exact" as const, calendar_name:"Bell", fictional_label:"Third Bell"}
        : a),
  };
  const pair = {leftAnchorId:"N01", rightAnchorId:"N02"};
  it("compares matching exact current anchors without reordering fictional labels", () => {
    const before = JSON.stringify(sample);
    const result = deriveM32Explorer(sample,"fiction",pair,"bElL","current",0,"",["exact"],"Bell");
    expect(result.rows.map(row=>row.id)).toEqual(["N01","N02"]);
    expect(result.comparison?.relation).toBe("before");
    expect(result.comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1"]);
    expect(result.can_write).toBe(false);
    expect(JSON.stringify(sample)).toBe(before);
  });
  it("preserves explicit comparison when one or both selected anchors become hidden", () => {
    const initial = derive("", "all", 0, pair, sample);
    const one = derive("Tenth", "current", 0, pair, sample);
    const none = deriveM32Explorer(sample,"fiction",pair,"","current",0,"",["exact"],"Other");
    expect(one.rows.map(row=>row.id)).toEqual(["N01"]);
    expect(none.rows).toEqual([]);
    expect(initial.comparison?.relation).toBe("before");
    expect(one.comparison).toEqual(initial.comparison);
    expect(none.comparison).toEqual(initial.comparison);
    expect(none.can_write).toBe(false);
  });
  it("refuses historical selection even if a current namesake is visible", () => {
    const current = deriveM32Explorer(sample,"fiction",empty,"","current",0,"fiction-r2");
    expect(current.rows.map(row=>row.id)).toEqual(["same-name"]);
    for (const status of ["all","current","historical"] as const) {
      expect(()=>deriveM32Explorer(sample,"fiction",{leftAnchorId:"old",rightAnchorId:"same-name"},"",status,0,"fiction-r2")).toThrow();
      expect(()=>deriveM32Explorer(sample,"fiction",{leftAnchorId:"old",rightAnchorId:"old"},"",status,0,"fiction-r1")).toThrow();
    }
  });
});


describe("M3.2 Stage29 modern fixed pages and full witness boundary", () => {
  const sample: M32ChronologyProjection = {
    ...invented,
    anchors: invented.anchors.map(a => a.id === "N01"
      ? {...a, time_kind:"exact" as const, calendar_name:"Bell", fictional_label:"Tenth Bell"}
      : a.id === "N17"
        ? {...a, time_kind:"exact" as const, calendar_name:"Bell", fictional_label:"First Bell"}
        : a),
    precedences: [...invented.precedences, {id:"e3", universe_id:"fiction",
      before_anchor_id:"N03", after_anchor_id:"N17", status:"current", reason:"Continuation fictive"}],
  };
  const pair = {leftAnchorId:"N01", rightAnchorId:"N17"};
  it("keeps explicit cross-page selections and the full witness despite reversed source insertion", () => {
    const reversed = {...sample, anchors:[...sample.anchors].reverse()};
    const before = JSON.stringify(reversed);
    const first = derive("", "all", 0, pair, reversed);
    const middle = derive("", "all", 1, pair, reversed);
    const third = derive("", "all", 2, pair, reversed);
    expect(first.rows[0].id).toBe("N01");
    expect(third.rows[0].id).toBe("N17");
    expect(middle.rows.map(r=>r.id)).not.toContain("N01");
    expect(middle.rows.map(r=>r.id)).not.toContain("N17");
    expect(first.comparison?.relation).toBe("before");
    expect(first.comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1","e2","e3"]);
    expect(middle.comparison).toEqual(first.comparison);
    expect(third.comparison).toEqual(first.comparison);
    expect(JSON.stringify(reversed)).toBe(before);
  });
  it("keeps hidden intermediate witness edges and swaps relation without changing numeric pages", () => {
    const forward = derive("bell","current",0,pair,sample);
    const reverse = derive("bell","current",0,{leftAnchorId:"N17",rightAnchorId:"N01"},sample);
    expect(forward.rows.map(r=>r.id)).toEqual(["N01","N17"]);
    expect(reverse.rows).toEqual(forward.rows);
    expect(forward.comparison?.relation).toBe("before");
    expect(reverse.comparison?.relation).toBe("after");
    expect(forward.comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1","e2","e3"]);
    expect(reverse.comparison?.witness).toEqual(forward.comparison?.witness);
    expect(reverse.can_write).toBe(false);
  });
  it("rederives selected witness against the changed snapshot without stale cursor authority", () => {
    const initial = derive("", "current", 2, pair, sample);
    const changed = {...sample, precedences:sample.precedences.filter(e=>e.id!=="e3")};
    const updated = derive("", "current", 2, pair, changed);
    expect(initial.comparison?.relation).toBe("before");
    expect(updated.comparison?.relation).toBe("incomparable");
    expect(updated.comparison?.witness).toEqual([]);
    const missing = {...changed, anchors:changed.anchors.filter(a=>a.id!=="N17")};
    expect(()=>derive("", "current", 2, pair, missing)).toThrow();
    expect(initial.comparison?.witness.map(w=>w.precedence_id)).toEqual(["e1","e2","e3"]);
  });
});


describe("M3.2 Stage29 modern selection locators, no cursor", () => {
  const pair = {leftAnchorId:"N01", rightAnchorId:"N17"};
  const first = {state:"visible_in_filter", anchor_id:"N01", filtered_ordinal:1, page_index:0, ordinal_on_page:1};
  const third = {state:"visible_in_filter", anchor_id:"N17", filtered_ordinal:17, page_index:2, ordinal_on_page:1};
  it("locates both selections across pages with exact one-based filtered positions", () => {
    const data = {...invented, anchors:[...invented.anchors].reverse()};
    const before = JSON.stringify(data);
    for (const page of [0,1,2]) {
      const view = derive("", "all", page, pair, data);
      expect(view.selection_locations).toEqual({left:first,right:third});
    }
    const view = derive("", "all", third.page_index, pair, data);
    expect(view.rows[third.ordinal_on_page-1].id).toBe("N17");
    expect(JSON.stringify(data)).toBe(before);
  });
  it("rederives locations after filters hide or move a selection without changing the witness", () => {
    const selection = {leftAnchorId:"N01",rightAnchorId:"N03"};
    const original = derive("", "all", 0, selection);
    const hidden = derive("N03","current",0,selection);
    expect(hidden.selection_locations.left).toEqual({state:"filtered_out",anchor_id:"N01"});
    expect(hidden.selection_locations.right).toEqual({state:"visible_in_filter",anchor_id:"N03",
      filtered_ordinal:1,page_index:0,ordinal_on_page:1});
    expect(hidden.comparison).toEqual(original.comparison);
    const none = derive("","historical",0,selection);
    expect(none.selection_locations.right).toEqual({state:"filtered_out",anchor_id:"N03"});
    expect(none.comparison).toEqual(original.comparison);
  });
  it("distinguishes no selection from a hidden selection and supports the same ID twice", () => {
    expect(derive().selection_locations).toEqual({left:{state:"unselected",anchor_id:null},right:{state:"unselected",anchor_id:null}});
    const one = derive("N03","current",0,{leftAnchorId:"N01",rightAnchorId:null});
    expect(one.selection_locations).toEqual({left:{state:"filtered_out",anchor_id:"N01"},right:{state:"unselected",anchor_id:null}});
    const same = derive("","all",0,{leftAnchorId:"N17",rightAnchorId:"N17"});
    expect(same.selection_locations).toEqual({left:third,right:third});
    expect(same.comparison?.relation).toBe("same");
    expect(same.comparison?.witness).toEqual([]);
  });
  it("recomputes locators on changed fixtures and refuses absent selected IDs", () => {
    const changed = {...invented,anchors:invented.anchors.filter(a=>a.id!=="N04")};
    const view = derive("","all",2,pair,changed);
    expect(view.selection_locations.right).toEqual({state:"visible_in_filter",anchor_id:"N17",
      filtered_ordinal:16,page_index:1,ordinal_on_page:8});
    const missing = {...changed,anchors:changed.anchors.filter(a=>a.id!=="N17")};
    expect(()=>derive("","all",0,pair,missing)).toThrow();
    expect(()=>derive("","all",0,{leftAnchorId:"old",rightAnchorId:"N17"})).toThrow();
  });
  it("renders an explicit read-only locator section before any selection", () => {
    const markup = html();
    expect(markup).toContain('aria-label="Localisation des sélections fictives"');
    expect(markup).toContain("Positions de présentation uniquement");
    expect(markup).not.toContain("Afficher la page du premier événement");
  });
});
