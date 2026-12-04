import { useState } from "react";
import "./m32BrowserLab.css";
import { createRoot } from "react-dom/client";
import { M32SyntheticConsultationLab } from "./M32ChronologyConsultation";
import M32SyntheticEventExplorer from "./M32SyntheticEventExplorer";
import type { M32AnchorHistoryEvidence } from "./m32AnchorHistoryInspection";
import M32ManualChronologyLab from "./M32ManualChronologyLab";
import M32FictionalHumanOrderBatchLab from "./M32FictionalHumanOrderBatchLab";
import M32P3FictionalCommandWorkshop from "./M32P3FictionalCommandWorkshop";
import M32P4aStageReviewPanel from "./M32P4aStageReviewPanel";
import { startP3FictionalState } from "./m32P3FictionalCommandContract";
import type { M32ChronologyProjection } from "./M32ChronologyPreview";
import { startFictionalDraft, type FictionalRevision } from "./m32FictionalManualChronology";
import { startFictionalEventNotebook, createFictionalEvent, amendFictionalEvent, withdrawFictionalEvent } from "./m32FictionalEventNotebook";
import M32FictionalEventVersionPairLab from "./M32FictionalEventVersionPairLab";
import M32FictionalEventManualWorkshop from "./M32FictionalEventManualWorkshop";
import M32FictionalCorrectionHistory, { type M32FictionalCorrectionRow } from "./M32FictionalCorrectionHistory";
import M32P3fTwoNovelFictionalReview, { type P3fFictionalNovelInput } from "./M32P3fTwoNovelFictionalReview";

/** DISPOSABLE FICTITIOUS BROWSER TEST PAGE. NOT an App.tsx import or Tauri route.
 * No original user data, IPC, storage, fetch or filesystem reads.
 */
const first: M32ChronologyProjection = {
  universe_id: "fiction-world-one",
  reader_reveal_status: "not_authored",
  anchors: [
    { id: "A", universe_id: "fiction-world-one", time_kind: "exact",
      status: "current", calendar_name: "Calendrier des marées",
      fictional_label: "Troisième cloche", precision_text: null,
      source_revision_id: "invented-rev-A" },
    ...["B", "C", "D", ...Array.from({ length: 19 }, (_, i) => "N" + String(i + 1).padStart(2, "0"))].map(id => ({
      id, universe_id: "fiction-world-one", time_kind: "unknown" as const,
      status: "current" as const, calendar_name: null, fictional_label: null,
      precision_text: null, source_revision_id: null,
    })),
    { id: "retired", universe_id: "fiction-world-one", time_kind: "unknown",
      status: "revoked", calendar_name: null, fictional_label: null,
      precision_text: null, source_revision_id: null },
    { id: "escape-demo", universe_id: "fiction-world-one", time_kind: "exact",
      status: "superseded", calendar_name: "Marées",
      fictional_label: "<script>not executable()</script>", precision_text: null,
      source_revision_id: null },
  ],
  precedences: [
    { id: "human-ab", universe_id: "fiction-world-one",
      before_anchor_id: "A", after_anchor_id: "B", status: "current",
      reason: "Le messager arrive" },
    { id: "human-bc", universe_id: "fiction-world-one",
      before_anchor_id: "B", after_anchor_id: "C", status: "current",
      reason: "La porte s'ouvre" },
    { id: "retired-ad", universe_id: "fiction-world-one",
      before_anchor_id: "A", after_anchor_id: "D", status: "revoked",
      reason: "Ancien ordre retiré" },
  ],
  narration: [
    { universe_id: "fiction-world-one", scene_id: "s1",
      novel_id: "novel-1", novel_title: "Roman imaginaire",
      chapter_id: "chapter-1", chapter_title: "Premier chapitre",
      chapter_order: 0, scene_order: 0, scene_title: "L'ouverture" },
    { universe_id: "fiction-world-one", scene_id: "s3",
      novel_id: "novel-1", novel_title: "Roman imaginaire",
      chapter_id: "chapter-1", chapter_title: "Premier chapitre",
      chapter_order: 0, scene_order: 2, scene_title: "Le phare éteint" },
    { universe_id: "fiction-world-one", scene_id: "s2",
      novel_id: "novel-2", novel_title: "Deuxième roman imaginaire",
      chapter_id: "chapter-2", chapter_title: "Autre chapitre",
      chapter_order: 0, scene_order: 0, scene_title: "Le retour du messager" },
  ],
};

const firstAnchorHistory: readonly M32AnchorHistoryEvidence[] = [
  {kind:"replacement",universe_id:"fiction-world-one",anchor_id:"escape-demo",replacement_id:"A"},
  {kind:"withdrawal",universe_id:"fiction-world-one",anchor_id:"retired",reason:"Retrait fictif <script>not executable()</script>"},
];

/** Literal historical IDs; neither display text nor a mutable scene HEAD. */
const fictionalRevisions: readonly FictionalRevision[] = [
  { universe_id: "fiction-world-one", novel_id: "novel-1", scene_id: "s1",
    revision_id: "invented-rev-A", revision_label: "Ancienne rédaction A",
    fictional_character_ids: ["fiction-character-A"] },
  { universe_id: "fiction-world-one", novel_id: "novel-1", scene_id: "s1",
    revision_id: "invented-rev-B", revision_label: "Autre rédaction B",
    fictional_character_ids: ["fiction-character-B"] },
  { universe_id: "fiction-world-one", novel_id: "novel-2", scene_id: "s2",
    revision_id: "invented-rev-C", revision_label: "Deuxième roman - texte historique",
    fictional_character_ids: ["fiction-character-C"] },
];

const second: M32ChronologyProjection = {
  universe_id: "fiction-world-two",
  reader_reveal_status: "not_authored",
  anchors: ["K", "L"].map(id => ({
    id, universe_id: "fiction-world-two", time_kind: "unknown" as const,
    status: "current" as const, calendar_name: null,
    fictional_label: null, precision_text: null, source_revision_id: null,
  })),
  precedences: [],
  narration: [],
};

const cyclic: M32ChronologyProjection = {
  ...first,
  precedences: [...first.precedences, {
    id: "fiction-cycle", universe_id: "fiction-world-one",
    before_anchor_id: "C", after_anchor_id: "A",
    status: "current", reason: "Contradiction fictive",
  }],
};

/** Invented immutable descendants only, not a real SQLite history. */
const inventedCorrections: readonly M32FictionalCorrectionRow[] = [
  {
    id: "fiction-successor", universe_id: "fiction-world-one", kind: "successor",
    prior_successor_id: null, prior_chain_id: null,
    before_anchor_id: "A", after_anchor_id: "B", reason: "Reformulation humaine fictive",
    revocation_id: "fiction-withdraw-1", revocation_reason: "Auteur a retiré l'assertion",
  },
  {
    id: "fiction-chain-1", universe_id: "fiction-world-one", kind: "chain",
    prior_successor_id: "fiction-successor", prior_chain_id: null,
    before_anchor_id: "B", after_anchor_id: "C", reason: "Correction explicite",
    revocation_id: "fiction-withdraw-2", revocation_reason: "Auteur a révisé son ordre",
  },
  {
    id: "fiction-chain-2", universe_id: "fiction-world-one", kind: "chain",
    prior_successor_id: null, prior_chain_id: "fiction-chain-1",
    before_anchor_id: "C", after_anchor_id: "D", reason: "Dernier ordre humain fictif",
    revocation_id: null, revocation_reason: null,
  },
];
const invalidCorrectionCycle: readonly M32FictionalCorrectionRow[] = [
  inventedCorrections[0],
  { ...inventedCorrections[1], prior_successor_id: null, prior_chain_id: "fiction-chain-1" },
  inventedCorrections[2],
];

/** Completely invented sample, with withdrawal and hostile-looking text. */
function fictionalPairFixture(snapshot: M32ChronologyProjection, revisions: readonly FictionalRevision[]) {
  let book = startFictionalEventNotebook(startFictionalDraft(snapshot, revisions));
  const first = { title: "Première version inventée", note: "Note A", anchor_id: null,
    source_revision_id: null };
  book = createFictionalEvent(book, first);
  const id = book.events[0].event_id;
  book = amendFictionalEvent(book, id, { ...first, title: "Deuxième version inventée" },
    "Modification humaine inventée");
  book = amendFictionalEvent(book, id, { ...first, title: "<script>fiction-inerte</script>" },
    "Nouvelle correction inventée");
  book = createFictionalEvent(book, { ...first, title: "Événement retiré inventé" });
  const secondId = book.events.find(e => e.version === 1 && e.event_id !== id)!.event_id;
  return withdrawFictionalEvent(book, secondId, "Retrait manuel inventé");
}


/** P3f is a SEPARATE invented before/after review, not the Rust P2n DB snapshot. */
const inventedTwoNovelReview: P3fFictionalNovelInput = {
  data_origin: "fictional_browser_memory_only",
  production_writer_admitted: false,
  real_g3_authorized: false,
  universe_id: "fiction-world-one",
  novels: [
    { universe_id: "fiction-world-one", novel_id: "novel-1",
      novel_title: "Roman imaginaire", scene_id: "s1", anchor_id: "A",
      source_revision_id: "invented-rev-A", current_head_revision_id: "invented-rev-B" },
    { universe_id: "fiction-world-one", novel_id: "novel-2",
      novel_title: "Deuxième roman imaginaire", scene_id: "s2", anchor_id: "B",
      source_revision_id: "invented-rev-C", current_head_revision_id: "invented-rev-D" },
  ],
  revision_witnesses: [
    { universe_id: "fiction-world-one", novel_id: "novel-1", scene_id: "s1",
      revision_id: "invented-rev-A", role: "historical_source", anchor_id: "A" },
    { universe_id: "fiction-world-one", novel_id: "novel-1", scene_id: "s1",
      revision_id: "invented-rev-B", role: "current_head", anchor_id: null },
    { universe_id: "fiction-world-one", novel_id: "novel-2", scene_id: "s2",
      revision_id: "invented-rev-C", role: "historical_source", anchor_id: "B" },
    { universe_id: "fiction-world-one", novel_id: "novel-2", scene_id: "s2",
      revision_id: "invented-rev-D", role: "current_head", anchor_id: null },
  ],
  canon_claims: [
    { assertion_id: "p3i-home-one", universe_id: "fiction-world-one",
      novel_id: "novel-1", scene_id: "s1", source_revision_id: "invented-rev-A",
      entity_id: "messager", property_key: "refuge", literal_value: "Phare du Nord" },
    { assertion_id: "p3i-home-two", universe_id: "fiction-world-one",
      novel_id: "novel-2", scene_id: "s2", source_revision_id: "invented-rev-C",
      entity_id: "messager", property_key: "refuge", literal_value: "Port du Sud" },
    { assertion_id: "p3i-role-one", universe_id: "fiction-world-one",
      novel_id: "novel-1", scene_id: "s1", source_revision_id: "invented-rev-A",
      entity_id: "messager", property_key: "role", literal_value: "Éclaireur" },
    { assertion_id: "p3i-role-two", universe_id: "fiction-world-one",
      novel_id: "novel-2", scene_id: "s2", source_revision_id: "invented-rev-C",
      entity_id: "messager", property_key: "role", literal_value: "Éclaireur" },
  ],
  impact: {
    data_origin: "fictional_browser_memory_only",
    production_writer_admitted: false,
    real_g3_authorized: false,
    universe_id: "fiction-world-one",
    active_before: [
      { id: "old-cross-novel", universe_id: "fiction-world-one",
        before_anchor_id: "A", after_anchor_id: "B", origin: "original" },
      { id: "unchanged-unrelated", universe_id: "fiction-world-one",
        before_anchor_id: "C", after_anchor_id: "D", origin: "original" },
    ],
    active_after: [
      { id: "new-cross-novel", universe_id: "fiction-world-one",
        before_anchor_id: "B", after_anchor_id: "A", origin: "restatement" },
      { id: "unchanged-unrelated", universe_id: "fiction-world-one",
        before_anchor_id: "C", after_anchor_id: "D", origin: "original" },
    ],
  },
};

type Scenario = "one" | "two" | "cyclic";
function BrowserFixture() {
  const [scenario, setScenario] = useState<Scenario>("one");
  const [mode, setMode] = useState<"consultation" | "explorer" | "editor" | "history" | "event-form" | "version-compare" | "order-batch" | "p3-commands" | "p4-review" | "p3f-two-novels">("consultation");
  const snapshot = scenario === "two" ? second : scenario === "cyclic" ? cyclic : first;
  return <main aria-label="Laboratoire navigateur M3.2 exclusivement fictif">
    <h1>Tests navigateur — données imaginaires exclusivement</h1>
    <section aria-label="Commutateurs de scénarios fictifs">
      <button type="button" onClick={() => setScenario("two")}>
        Charger un autre univers fictif
      </button>
      <button type="button" onClick={() => setScenario("one")}>
        Revenir au premier univers fictif
      </button>
      <button type="button" onClick={() => setScenario("cyclic")}>
        Charger un cycle fictif invalide
      </button>
    </section>
    <section aria-label="Choix des interfaces fictives">
      <button type="button" onClick={() => setMode("explorer")}>
        Afficher l'explorateur fictif
      </button>
      <button type="button" onClick={() => setMode("consultation")}>
        Afficher le parcours de consultation fictif
      </button>
      <button type="button" onClick={() => setMode("p3-commands")}>
        Ouvrir P3a — commandes fictives typées
      </button>
      <button type="button" onClick={() => setMode("p4-review")}>
        Ouvrir P4a — revue humaine fictive
      </button>
      <button type="button" onClick={() => setMode("p3f-two-novels")}>
        Voir deux romans et leurs sources historiques fictives
      </button>
      <button type="button" onClick={() => setMode("order-batch")}>
        Préparer un lot de précédences humaines fictives
      </button>
      <button type="button" onClick={() => setMode("editor")}>
        Ouvrir l'atelier manuel fictif
      </button>
      <button type="button" onClick={() => setMode("history")}>
        Afficher l'historique fictif des corrections
      </button>
      <button type="button" onClick={() => setMode("version-compare")}>
        Comparer deux versions fictives (laboratoire)
      </button>
      <button type="button" onClick={() => setMode("event-form")}>
        Ouvrir le carnet d'événements fictifs
      </button>
    </section>
    {mode === "p3f-two-novels" ? scenario !== "one"
      ? <p role="alert">Revue inter-romans fictive refusée pour cet Univers.</p>
      : <M32P3fTwoNovelFictionalReview key={scenario} input={inventedTwoNovelReview} />
      : mode === "p3-commands" ? <M32P3FictionalCommandWorkshop
        key={scenario} initial={snapshot}
        revisions={scenario === "two" ? [] : fictionalRevisions} />
      : mode === "p4-review" ? scenario === "cyclic"
      ? <p role="alert">Cycle fictif refusé pour la revue P4a.</p>
      : <M32P4aStageReviewPanel key={scenario}
          initial={startP3FictionalState(snapshot, scenario === "two" ? [] : fictionalRevisions)}
          command={{
            kind: "create_precedence",
            universe_id: snapshot.universe_id,
            relation: {
              before_anchor_id: scenario === "two" ? "K" : "A",
              after_anchor_id: scenario === "two" ? "L" : "D",
              reason: "Décision temporelle explicite inventée",
            },
          }} alternateCommand={scenario === "two" ? {
            kind: "create_anchor_with_optional_relation",
            universe_id: snapshot.universe_id,
            time: { kind: "unknown", calendar: "", label: "", precision: "" },
            relation: null,
          } : {
            kind: "revoke_precedence",
            universe_id: snapshot.universe_id,
            precedence_id: "human-ab",
            reason: "Ancien lien explicitement retiré par l'auteur inventé",
          }} />
      : mode === "order-batch" ? scenario === "cyclic"
      ? <p role="alert">Lot de précédences refusé : graphe fictif cyclique.</p>
      : <M32FictionalHumanOrderBatchLab key={scenario} initial={snapshot}
          revisions={scenario === "two" ? [] : fictionalRevisions} />
      : mode === "version-compare" ? scenario === "cyclic"
      ? <p role="alert">Cycle fictif refusé pour la comparaison de versions.</p>
      : <M32FictionalEventVersionPairLab key={scenario}
          notebook={fictionalPairFixture(snapshot,
            scenario === "two" ? [] : fictionalRevisions)} />
      : mode === "event-form" ? scenario === "cyclic"
      ? <p role="alert">Cycle fictif refusé pour le carnet manuel.</p>
      : <M32FictionalEventManualWorkshop key={scenario}
          initial={startFictionalEventNotebook(startFictionalDraft(snapshot,
            scenario === "two" ? [] : fictionalRevisions))} />
      : mode === "history"
      ? <M32FictionalCorrectionHistory expectedUniverseId={snapshot.universe_id}
          records={scenario === "two" ? [] : scenario === "cyclic"
            ? invalidCorrectionCycle : inventedCorrections} />
      : mode === "editor"
      ? <M32ManualChronologyLab key={scenario} initial={snapshot}
          revisions={scenario === "two" ? [] : fictionalRevisions} />
      : mode === "consultation" ? <M32SyntheticConsultationLab
        scenarioKey={scenario}
        expectedUniverseId={snapshot.universe_id}
        snapshot={snapshot}
      /> : <M32SyntheticEventExplorer
        scenarioKey={scenario}
        expectedUniverseId={snapshot.universe_id}
        snapshot={snapshot}
        historyEvidence={scenario === "two" ? [] : firstAnchorHistory}
      />}
    <p>Aucun événement dans cette page ne provient d'une base opérateur.</p>
  </main>;
}
const mount = document.getElementById("m32-browser-lab-root");
if (!mount) throw new Error("No isolated synthetic browser root");
createRoot(mount).render(<BrowserFixture />);
