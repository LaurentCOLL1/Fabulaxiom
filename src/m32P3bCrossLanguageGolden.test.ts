import { describe, expect, it, vi } from "vitest";
import fixture from "../fixtures/m32_p3b_typed_chronology_contract_v1.json";
import type { M32ChronologyProjection } from "./M32ChronologyPreview";
import type { FictionalRevision } from "./m32FictionalManualChronology";
import {
  P3_NEW_ANCHOR, applyP3FictionalCommand, createP3Session,
  startP3FictionalState,
} from "./m32P3FictionalCommandContract";

/**
 * P3b: independent TS reading of the SAME Git blob also included by a
 * cfg(test)-only Rust P2b actor fixture. No cross-runtime calls or IPC.
 */
function synthetic() {
  const snapshot: M32ChronologyProjection = {
    universe_id: fixture.universe_id, reader_reveal_status: "not_authored",
    anchors: [], precedences: [],
    narration: [{
      universe_id: fixture.universe_id, novel_id: fixture.novel_id,
      novel_title: "Roman entièrement inventé", chapter_id: "fiction-c1",
      chapter_title: "Chapitre inventé", chapter_order: 0,
      scene_id: fixture.scene_id, scene_title: "Scène inventée", scene_order: 0,
    }],
  };
  const history: readonly FictionalRevision[] = [
    { universe_id: fixture.universe_id, novel_id: fixture.novel_id,
      scene_id: fixture.scene_id, revision_id: fixture.historical_revision_id,
      revision_label: "Version historique fictive" },
    { universe_id: fixture.universe_id, novel_id: fixture.novel_id,
      scene_id: fixture.scene_id, revision_id: fixture.current_head_revision_id,
      revision_label: "Version fictive courante" },
  ];
  return startP3FictionalState(snapshot, history);
}
function applyGolden() {
  let state = synthetic();
  for (const op of fixture.anchor_commands) {
    const prior = state;
    const relation = op.relation === null ? null : {
      before_anchor_id: op.relation.before_anchor_id,
      after_anchor_id: op.relation.after_anchor_id,
      reason: op.relation.reason,
    };
    state = applyP3FictionalCommand(state, {
      kind: "create_anchor_with_optional_relation",
      universe_id: fixture.universe_id,
      time: {
        kind: "relative", calendar: "", label: "", precision: "",
        source_revision_id: op.source_revision_id,
        source_scene_id: fixture.scene_id,
      },
      relation,
    });
    expect(state.draft.snapshot.anchors.slice(-1)[0]?.id).toBe(op.anchor_id);
    expect(prior.commands_committed + 1).toBe(state.commands_committed);
    expect(prior.draft.snapshot.anchors.length + 1).toBe(state.draft.snapshot.anchors.length);
  }
  return state;
}
describe("P3b shared fixture-only contract in TypeScript", () => {
  it("01 verifies source identity marker and refuses production claims", async () => {
    expect(fixture.contract_version).toBe(1);
    expect(fixture.data_origin).toBe("fictional_cross_language_test_only");
    expect(fixture.fixture_name).toBe("invented_isolated_chronology_v1");
    expect(fixture.universe_id.startsWith("fiction-")).toBe(true);
    expect(fixture.production_ipc_authorized).toBe(false);
    expect(fixture.operator_data_authorized).toBe(false);
    expect(fixture.writer_admitted).toBe(false);
    const state = synthetic();
    const session = createP3Session(state);
    const pages = fixture.event_pages;
    // Exercise the workshop reader with the same unordered input and
    // duplicate titles used by the Rust actor, independently of its replies.
    const catalog = new Map([
      [fixture.universe_id, [
        { id: "fiction-event-b", name: "Eclipse" },
        { id: "fiction-event-a", name: "Eclipse" },
      ]],
      ["fiction-other", [{ id: "foreign", name: "Autre univers" }]],
    ]);
    const reader = session.createSampleReader(state, catalog);
    const signal = new AbortController().signal;
    expect(pages.refused).toHaveLength(11);
    for (const invalid of pages.refused) {
      expect(() => session.begin(state).prepareEventPage(invalid)).toThrow(/P3 fictif/);
      const bytes = new TextEncoder().encode(JSON.stringify({ request_id: 1, query: invalid }));
      await expect(reader(bytes, signal)).rejects.toThrow(/P3 fictif/);
    }
    for (const valid of [pages.first, pages.next]) {
      const prepared = session.begin(state).prepareEventPage(valid);
      expect(prepared).toEqual(valid);
      expect(prepared).not.toBe(valid);
    }
    const replies = fixture.event_replies;
    for (const key of ["first", "next"] as const) {
      const pendingRead = session.requestEventPage(state, pages[key]);
      expect(pendingRead.query).toEqual(replies[key].query);
      const reply = replies[key];
      expect(pendingRead.request_id).toBe(reply.request_id);
      const wire = fixture.event_json[key];
      expect(pendingRead.requestJson).toBe(wire.request);
      expect(JSON.stringify(reply)).toBe(wire.reply);
      const utf8 = new TextEncoder();
      expect(pendingRead.requestBytes).toEqual(utf8.encode(wire.request));
      const actual = await reader(pendingRead.requestBytes, signal);
      expect(new Uint8Array(actual)).toEqual(utf8.encode(wire.reply));
      const page = pendingRead.receiveBytes(actual);
      expect(page).toEqual(replies[key].page);
      expect(page.events[0]).not.toBe(replies[key].page.events[0]);
      expect(() => pendingRead.receive(reply)).toThrow(/périmée/);
    }
    // A second panel can start with the same state and catalog. It still
    // must not dispatch the first panel's reader or reuse its reservation.
    const other = createP3Session(state);
    await expect(other.readEventPage(state, pages.first, reader))
      .rejects.toThrow(/^P3 fictif : Lecteur fictif périmé\.$/);
    const foreign = other.requestEventPage(state, pages.first);
    const own = session.requestEventPage(state, pages.first);
    await expect(reader(foreign.requestBytes, signal)).rejects.toThrow(/Lecture fictive refusée/);
    // An undecodable request must not consume the live request or disclose
    // the decoder's platform-specific diagnostic.
    const invalidBytes = new Uint8Array([0xff]);
    await expect(reader(invalidBytes, signal))
      .rejects.toThrow(/^P3 fictif : Demande binaire invalide\.$/);
    const ownBytes = await reader(own.requestBytes, signal);
    await expect(reader(own.requestBytes, signal)).rejects.toThrow(/Lecture fictive refusée/);
    expect(own.receiveBytes(ownBytes)).toEqual(replies.first.page);
    const otherReader = other.createSampleReader(state, catalog);
    expect(foreign.receiveBytes(await otherReader(foreign.requestBytes, signal)))
      .toEqual(replies.first.page);
    const between = { ...pages.next, after_id: "fiction-event-aa" };
    await expect(session.readEventPage(state, between, reader)).resolves.toEqual(replies.next.page);
    // The local index is bounded before any row is read and keeps its
    // own sorted values, even if the original catalog changes between pages.
    const rows = Array.from({ length: 512 }, (_, i) => ({
      id: "ev-" + String(511 - i).padStart(3, "0"), name: "Eclipse",
    }));
    const samples = new Map([[fixture.universe_id, rows]]);
    const indexed = session.createSampleReader(state, samples);
    rows[0].name = "Modified";
    const tail = { ...pages.first, after_id: "ev-510", limit: 32 };
    await expect(session.readEventPage(state, tail, indexed)).resolves.toEqual({
      events: [{ id: "ev-511", name: "Eclipse" }], has_more: false,
    });
    await expect(session.readEventPage(state, { ...tail, after_id: "ev-511" }, indexed))
      .resolves.toEqual({ events: [], has_more: false });
    rows.length = 513;
    Object.defineProperty(rows, "0", { get() { throw Error("Row accessed before size check"); } });
    expect(() => session.createSampleReader(state, samples)).toThrow(/Taille du catalogue/);
    // Same UTF-16 boundary and ASCII identifier limit as the RAM actor.
    const edgeName = "界".repeat(158) + "🚂";
    const bindRow = (id: string, name: string) => session.createSampleReader(
      state, new Map([[fixture.universe_id, [{ id, name }]]]),
    );
    await expect(session.readEventPage(state, pages.first, bindRow("a", edgeName)))
      .resolves.toEqual({ events: [{ id: "a", name: edgeName }], has_more: false });
    expect(() => bindRow("b", "x".repeat(159) + "🚂")).toThrow(/Événement invalide/);
    expect(() => bindRow("c", "界".repeat(161))).toThrow(/Événement invalide/);
    expect(() => bindRow("z".repeat(161), "Eclipse")).toThrow(/Événement invalide/);
    const jsonRead = session.requestEventPage(state, pages.first);
    const json = JSON.stringify({ ...replies.first, request_id: jsonRead.request_id });
    expect(jsonRead.receiveJson(json)).toEqual(replies.first.page);
    for (const invalid of [json, new Uint8Array([0xff]).buffer, new ArrayBuffer(32769)]) {
      const read = session.requestEventPage(state, pages.first);
      expect(() => read.receiveBytes(invalid)).toThrow(/^P3 fictif : Réponse binaire invalide\.$/);
      expect(() => read.receiveBytes(invalid)).toThrow(/périmée/);
    }
    const malformed = session.requestEventPage(state, pages.first);
    expect(() => malformed.receiveJson('{"INVENTED_TEXT":')).toThrow(/^P3 fictif : Réponse JSON invalide\.$/);
    expect(() => malformed.receive(replies.first)).toThrow(/périmée/);
    const oversized = session.requestEventPage(state, pages.first);
    expect(() => oversized.receiveJson("é".repeat(16385))).toThrow(/Taille de réponse/);
    const duplicate = session.requestEventPage(state, pages.first);
    const validJson = JSON.stringify({ ...replies.first, request_id: duplicate.request_id });
    expect(() => duplicate.receiveJson('{"request_id":0,' + validJson.slice(1))).toThrow(/JSON invalide/);
    const first = replies.first;
    const event = first.page.events[0]!;
    for (const invalid of [
      replies.next, { ...first, path: "invented" },
      { ...first, page: { ...first.page, events: [event, event] } },
      { ...first, page: { ...first.page, events: [] } },
      { ...first, page: { ...first.page, events: [{ ...event, name: "x".repeat(161) }] } },
      { ...first, page: { ...first.page, events: [{ ...event, sql: "invented" }] } },
    ]) {
      const pendingRead = session.requestEventPage(state, pages.first);
      expect(() => pendingRead.receive({ ...invalid, request_id: pendingRead.request_id }))
        .toThrow(/P3 fictif/);
    }
    const repeated = session.requestEventPage(state, pages.next);
    expect(() => repeated.receive({ ...replies.next, request_id: repeated.request_id, page: first.page })).toThrow(/hors ordre/);
    const late = session.requestEventPage(state, pages.first);
    const reset = session.reset(state.draft.snapshot, state.draft.revisions);
    const stale = { ...first, request_id: late.request_id };
    const again = session.requestEventPage(reset, pages.first);
    // A retained handle must refuse before decoding, including the second
    // reader of the same generation. The new reservation remains intact.
    for (const old of [reader, indexed]) {
      await expect(old(invalidBytes, signal)).rejects.toThrow(/^P3 fictif : Lecteur fictif périmé\.$/);
    }
    expect(again.query).toEqual(late.query);
    expect(again.request_id).toBeGreaterThan(late.request_id);
    expect(() => late.receive(stale)).toThrow(/périmée/);
    // Misrouting the old reply to the new receiver must fail too.
    expect(() => again.receive(stale)).toThrow(/Réponse périmée/);
    // An old reader would generate a fresh request_id for the same world.
    // Reject it before dispatch, then prove a newly bound reader still works.
    await expect(session.readEventPage(reset, pages.first, reader))
      .rejects.toThrow(/^P3 fictif : Lecteur fictif périmé\.$/);
    await expect(session.readEventPage(reset, pages.first, session.createSampleReader(reset, catalog)))
      .resolves.toEqual(first.page);
    // Resetting one panel leaves the other live until its own commit.
    await expect(other.readEventPage(state, pages.first, otherReader)).resolves.toEqual(first.page);
    const committed = other.begin(state).commit({
      kind: "create_anchor_with_optional_relation", universe_id: fixture.universe_id,
      time: { kind: "unknown", calendar: "", label: "", precision: "" }, relation: null,
    });
    await expect(otherReader(invalidBytes, signal)).rejects.toThrow(/^P3 fictif : Lecteur fictif périmé\.$/);
    const currentReader = other.createSampleReader(committed, catalog);
    await expect(other.readEventPage(committed, pages.first, currentReader)).resolves.toEqual(first.page);
    other.close(committed);
    await expect(currentReader(invalidBytes, signal)).rejects.toThrow(/^P3 fictif : Lecteur fictif périmé\.$/);
    const pending = session.begin(reset);
    session.reset(state.draft.snapshot, state.draft.revisions);
    expect(() => pending.prepareEventPage(pages.next)).toThrow(/périmée/);
    // The local reader can stall or reply after its reservation is revoked.
    const asyncSession = createP3Session(state);
    const respond = (bytes: Uint8Array) => {
      const request = JSON.parse(new TextDecoder().decode(bytes));
      expect(request).toEqual({ request_id: expect.any(Number), query: pages.first });
      return new TextEncoder().encode(JSON.stringify({
        ...first, request_id: request.request_id,
      })).buffer;
    };
    await expect(asyncSession.readEventPage(state, pages.first, async () => {
      throw Error("INVENTED_PRIVATE_DIAGNOSTIC");
    })).rejects.toThrow(/^P3 fictif : Lecture fictive indisponible\.$/);
    let release!: () => void;
    let oldSignal!: AbortSignal;
    const delayed = asyncSession.readEventPage(state, pages.first, (bytes, signal) => {
      oldSignal = signal;
      return new Promise<ArrayBuffer>(resolve => { release = () => resolve(respond(bytes)); });
    });
    expect(() => asyncSession.begin(state)).toThrow(/occupé/);
    const reopened = asyncSession.reset(state.draft.snapshot, state.draft.revisions);
    const fresh = asyncSession.readEventPage(reopened, pages.first, async bytes => respond(bytes));
    await expect(delayed).rejects.toThrow(/Lecture annulée/);
    expect(oldSignal.aborted).toBe(true);
    release();
    await expect(fresh).resolves.toEqual(first.page);
    const stalled = () => new Promise<ArrayBuffer>(() => {});
    vi.useFakeTimers();
    try {
      // Detaching one panel releases its slot before the next read, even
      // if the old reader ignores cancellation and produces a late reply.
      const panel = new AbortController();
      const detached = asyncSession.readEventPage(reopened, pages.first, (bytes, signal) => {
        oldSignal = signal;
        return new Promise<ArrayBuffer>(resolve => { release = () => resolve(respond(bytes)); });
      }, panel.signal);
      panel.abort("INVENTED_PRIVATE_REASON");
      expect(vi.getTimerCount()).toBe(0);
      const replacement = asyncSession.requestEventPage(reopened, pages.first);
      await expect(detached).rejects.toThrow(/^P3 fictif : Lecture annulée\.$/);
      expect(oldSignal.aborted).toBe(true);
      expect(oldSignal.reason).not.toBe(panel.signal.reason);
      expect(vi.getTimerCount()).toBe(0);
      release();
      await expect(asyncSession.readEventPage(reopened, pages.first, stalled, panel.signal))
        .rejects.toThrow(/Lecture annulée/);
      expect(replacement.receiveBytes(respond(replacement.requestBytes))).toEqual(first.page);
      const timed = asyncSession.readEventPage(reopened, pages.first, stalled);
      const expiry = expect(timed).rejects.toThrow(/Délai de lecture dépassé/);
      await vi.advanceTimersByTimeAsync(5000);
      await expiry;
      expect(vi.getTimerCount()).toBe(0);
      const closingPanel = new AbortController();
      const removed = vi.spyOn(closingPanel.signal, "removeEventListener");
      const closing = asyncSession.readEventPage(reopened, pages.first, stalled, closingPanel.signal);
      asyncSession.close(reopened);
      expect(vi.getTimerCount()).toBe(0);
      expect(removed).toHaveBeenCalledWith("abort", expect.any(Function));
      removed.mockRestore();
      await expect(closing).rejects.toThrow(/Lecture annulée/);
      expect(vi.getTimerCount()).toBe(0);
    } finally {
      vi.useRealTimers();
    }
    expect(state.commands_committed).toBe(0);
    expect(state.draft.audit).toHaveLength(0);
    expect(fixture.negative_cases).toEqual([
      "missing_predecessor_rollback", "reverse_cycle_refused",
      "foreign_universe_refused", "wrong_revision_source_refused",
    ]);
  });
  it("02 executes shared goldens without inventing a total temporal order", () => {
    const state = applyGolden();
    expect(state.commands_committed).toBe(3);
    expect(state.real_g3_authorized).toBe(false);
    expect(state.draft.snapshot.anchors.map(a => a.id))
      .toEqual(fixture.expected_current_anchor_ids);
    expect(state.draft.snapshot.anchors.every(a =>
      a.source_revision_id === fixture.historical_revision_id)).toBe(true);
    const edges = state.draft.snapshot.precedences.map(e => ({
      id:e.id,before_anchor_id:e.before_anchor_id,after_anchor_id:e.after_anchor_id,
    }));
    expect(edges).toEqual(fixture.expected_precedences);
    expect(edges.some(e =>
      e.before_anchor_id === fixture.expected_incomparable_anchor_id ||
      e.after_anchor_id === fixture.expected_incomparable_anchor_id)).toBe(false);
    expect(state.draft.snapshot.reader_reveal_status).toBe("not_authored");
  });
  it("03 invalid relation rolls back state, cycle and foreign world refuse", () => {
    const state=applyGolden(), before=JSON.stringify(state);
    expect(() => applyP3FictionalCommand(state, {
      kind:"create_anchor_with_optional_relation",universe_id:fixture.universe_id,
      time:{kind:"relative",calendar:"",label:"",precision:""},
      relation:{before_anchor_id:"missing",after_anchor_id:P3_NEW_ANCHOR,
        reason:"Lien inexistant"},
    })).toThrow();
    expect(() => applyP3FictionalCommand(state, {
      kind:"create_precedence",universe_id:fixture.universe_id,
      relation:{before_anchor_id:fixture.expected_current_anchor_ids[1],
        after_anchor_id:fixture.expected_current_anchor_ids[0],
        reason:"Cycle interdit"},
    })).toThrow(/cycle/);
    expect(() => applyP3FictionalCommand(state, {
      kind:"create_precedence",universe_id:"fiction-foreign",
      relation:{before_anchor_id:fixture.expected_current_anchor_ids[0],
        after_anchor_id:fixture.expected_current_anchor_ids[2],
        reason:"Univers étranger"},
    })).toThrow();
    expect(JSON.stringify(state)).toBe(before);
  });
  it("04 historical source ID is exact, wrong scene or revision refuses", () => {
    const state = applyGolden();
    expect(() => applyP3FictionalCommand(state, {
      kind:"create_anchor_with_optional_relation",universe_id:fixture.universe_id,
      time:{kind:"relative",calendar:"",label:"",precision:"",
        source_scene_id: "invented-foreign-scene",
        source_revision_id:fixture.historical_revision_id},
      relation:null,
    })).toThrow();
    expect(() => applyP3FictionalCommand(state, {
      kind:"create_anchor_with_optional_relation",universe_id:fixture.universe_id,
      time:{kind:"relative",calendar:"",label:"",precision:"",
        source_scene_id: fixture.scene_id,
        source_revision_id:"not-in-invented-history"},
      relation:null,
    })).toThrow();
    expect(state.draft.snapshot.anchors.length).toBe(3);
  });
});
