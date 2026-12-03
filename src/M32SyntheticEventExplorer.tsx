import { useId, useState, type ReactElement } from "react";
import { inspectM32AnchorHistory, type M32AnchorHistoryEvidence, type M32AnchorHistoryView } from "./m32AnchorHistoryInspection";
import { compareM32IdentityScalars, type M32ChronologyProjection, type M32TimeKind } from "./M32ChronologyPreview";
import M32ChronologyConsultation, {
  EMPTY_M32_CONSULTATION_SELECTION,
  chooseM32ConsultationAnchor,
  inspectM32Consultation,
  type M32ConsultationSelection,
  type M32ConsultationSide,
} from "./M32ChronologyConsultation";

/** Unmounted synthetic laboratory explorer, NEVER a source reader or Tauri IPC. */
export type M32ExplorerStatus = "current" | "revoked" | "superseded";
export type M32ExplorerFilter = "all" | "current" | "historical" | "revoked" | "superseded"
  | "current-or-revoked" | "current-or-superseded" | "none";
const STATUSES: readonly M32ExplorerStatus[] = Object.freeze(["current", "revoked", "superseded"]);
const STATUS_PRESETS: Readonly<Record<M32ExplorerFilter, readonly M32ExplorerStatus[]>> = {
  all: STATUSES, current: ["current"], historical: ["revoked", "superseded"],
  revoked: ["revoked"], superseded: ["superseded"],
  "current-or-revoked": ["current", "revoked"],
  "current-or-superseded": ["current", "superseded"], none: [],
};
function isStatusPreset(value: unknown): value is M32ExplorerFilter {
  return typeof value === "string" && Object.prototype.hasOwnProperty.call(STATUS_PRESETS, value);
}
export const M32_EXPLORER_PAGE_SIZE = 8;
const TIME_KINDS: readonly M32TimeKind[] = Object.freeze(["exact", "approximate", "relative", "unknown"]);
const TIME_KIND_LABELS: Record<M32TimeKind, string> = {
  exact: "Date fictive exacte",
  approximate: "Période approximative",
  relative: "Position relative",
  unknown: "Date inconnue",
};
export type M32ExplorerStatusCounts = Readonly<{ current: number; revoked: number; superseded: number; total: number; }>;
export type M32ExplorerRevisionChoice = Readonly<{
  id: string;
  anchor_count: number;
  historical_count: number;
}>;
export type M32ExplorerRow = Readonly<{
  id: string;
  label: string;
  precision: string | null;
  window_start_text: string | null;
  window_end_text: string | null;
  calendar_name: string | null;
  calendar_id: string | null;
  status: "current" | "revoked" | "superseded";
  revision: string | null;
}>;
/** Presentation only: one-based display ordinals, zero-based page index for UI navigation.
 * No cursor, snapshot token, source insertion order or world-time authority. */
export type M32ExplorerSelectionLocator =
  | Readonly<{ state: "unselected"; anchor_id: null }>
  | Readonly<{ state: "filtered_out"; anchor_id: string }>
  | Readonly<{ state: "visible_in_filter"; anchor_id: string;
      filtered_ordinal: number; page_index: number; ordinal_on_page: number }>;
export type M32ExplorerView = Readonly<{
  selection_locations: Readonly<{ left: M32ExplorerSelectionLocator; right: M32ExplorerSelectionLocator }>;
  rows: readonly M32ExplorerRow[];
  count: number;
  page: number;
  pageCount: number;
  comparison: ReturnType<typeof inspectM32Consultation>["comparison"];
  source_kind: "invented_only";
  can_write: false;
  source_revision_filter: string;
  revision_choices: readonly M32ExplorerRevisionChoice[];
  status_counts: M32ExplorerStatusCounts;
  calendar_name_filter: string;
  calendar_names: readonly string[];
  calendar_id_filter: string;
  calendar_ids: readonly string[];
}>;

// A display name is not a calendar ID. No normalization, inference or joins.
function validCalendarFilter(value: unknown): value is string {
  if (typeof value !== "string" || value.length > 256 ||
      (value !== "" && value.trim().length === 0)) return false;
  for (const scalar of value) {
    const cp = scalar.codePointAt(0)!;
    if (cp >= 0xD800 && cp <= 0xDFFF) return false;
  }
  return true;
}
function refused(): never {
  throw new Error("Explorateur M3.2 fictif refusé");
}

/** Filters only the EXPLORER list, never removes source nodes from the graph.
 * The complete active-graph veto and current-ID admission run before filtering.
 * Paging never silently clears/replaces an existing comparison.
 */
export function deriveM32Explorer(
  snapshot: M32ChronologyProjection | null,
  universeId: string,
  selection: M32ConsultationSelection,
  query: string,
  status: M32ExplorerFilter | readonly M32ExplorerStatus[],
  requestedPage: number,
  sourceRevisionId = "",
  timeKinds: readonly M32TimeKind[] = TIME_KINDS,
  calendarName = "",
  calendarId = "",
): M32ExplorerView {
  // This filter is an exact, case-sensitive historical revision ID.
  // It never creates a join to narration, a scene HEAD or a real SQLite row.
  if (typeof sourceRevisionId !== "string" || sourceRevisionId.length > 256 ||
      (sourceRevisionId !== "" && sourceRevisionId.trim().length === 0)) return refused();
  for (let i = 0; i < sourceRevisionId.length;) {
    const scalar = sourceRevisionId.codePointAt(i)!;
    if (scalar >= 0xD800 && scalar <= 0xDFFF) return refused();
    i += scalar > 0xFFFF ? 2 : 1;
  }
  if (typeof query !== "string" || query.length > 160 ||
      !Number.isSafeInteger(requestedPage) || requestedPage < 0) {
    return refused();
  }
  // A text query is a bounded presentation literal, not a cursor or a date.
  for (const scalar of query) {
    const cp = scalar.codePointAt(0)!;
    if (cp >= 0xD800 && cp <= 0xDFFF) return refused();
  }
  const requestedStatuses = isStatusPreset(status) ? STATUS_PRESETS[status] : status;
  if (!Array.isArray(requestedStatuses) || requestedStatuses.length > STATUSES.length) return refused();
  const selectedStatuses = new Set<M32ExplorerStatus>();
  for (const value of requestedStatuses) {
    if (!STATUSES.includes(value) || selectedStatuses.has(value)) return refused();
    selectedStatuses.add(value);
  }
  // An empty selection means no visible rows, not an implicit "all".
  if (!Array.isArray(timeKinds) || timeKinds.length > TIME_KINDS.length) return refused();
  const selectedKinds = new Set<M32TimeKind>();
  for (const kind of timeKinds) {
    if (!TIME_KINDS.includes(kind) || selectedKinds.has(kind)) return refused();
    selectedKinds.add(kind);
  }
  if (!validCalendarFilter(calendarName) || !validCalendarFilter(calendarId)) return refused();
  const approved = inspectM32Consultation(snapshot, universeId, selection);
  const normalized = query.trim().toLowerCase();
  // NFC is a presentation-only comparison of labels and approximate precision; never normalize IDs,
  // revision filters, the validated graph, or the displayed original text.
  const normalizedTextQuery = query.trim().normalize("NFC").toLowerCase().normalize("NFC");
  const anchors = approved.snapshot?.anchors ?? [];
  // Identity suggestions use the entire validated fictional graph, not the
  // currently visible rows; these counts never authenticate provenance.
  const status_counts = { current: 0, revoked: 0, superseded: 0, total: anchors.length };
  const counts = new Map<string, { anchor_count: number; historical_count: number }>();
  for (const anchor of anchors) {
    if (anchor.status === "current") status_counts.current += 1;
    else if (anchor.status === "revoked") status_counts.revoked += 1;
    else if (anchor.status === "superseded") status_counts.superseded += 1;
    else return refused();
    const revision = anchor.source_revision_id;
    // The exact search field is bounded to 256 UTF-16 code units.
    if (revision === null || revision.length > 256) continue;
    const prior = counts.get(revision) ?? { anchor_count: 0, historical_count: 0 };
    counts.set(revision, {
      anchor_count: prior.anchor_count + 1,
      historical_count: prior.historical_count + (anchor.status === "current" ? 0 : 1),
    });
  }
  const revision_choices: M32ExplorerRevisionChoice[] = [...counts.entries()]
    .map(([id, value]) => ({ id, ...value }))
    .sort((a, b) => compareM32IdentityScalars(a.id, b.id));
  const calendar_names = [...new Set(anchors
    .map(a => a.calendar_name)
    .filter((name): name is string => validCalendarFilter(name) && name !== ""))]
    .sort(compareM32IdentityScalars);
  const calendar_ids = [...new Set(anchors
    .map(a => a.calendar_id)
    .filter((id): id is string => typeof id === "string"))]
    .sort(compareM32IdentityScalars);
  const filtered = anchors.filter(a => {
    // Historical subtypes remain distinguishable: a human can inspect a
    // revocation without silently conflating it with a supersession.
    const statusMatch = selectedStatuses.has(a.status);
    const revisionMatch = sourceRevisionId === "" ||
      a.source_revision_id === sourceRevisionId;
    const textMatch = !normalized ||
      a.id.toLowerCase().includes(normalized) ||
      (a.fictional_label ?? "").normalize("NFC").toLowerCase().normalize("NFC")
        .includes(normalizedTextQuery) ||
      (a.time_kind === "approximate" &&
        [a.window_start_text, a.window_end_text, a.precision_text].some(value =>
          typeof value === "string" &&
          value.normalize("NFC").toLowerCase().normalize("NFC").includes(normalizedTextQuery)));
    return statusMatch && revisionMatch && textMatch && selectedKinds.has(a.time_kind) &&
      (calendarName === "" || a.calendar_name === calendarName) &&
      (calendarId === "" || a.calendar_id === calendarId);
  }).sort((a, b) => compareM32IdentityScalars(a.id, b.id));
  const pageCount = Math.max(1, Math.ceil(filtered.length / M32_EXPLORER_PAGE_SIZE));
  const page = Math.min(requestedPage, pageCount - 1);
  // Selection and the entire graph have already passed consultation validation.
  // Compute locations from the same sorted filtered array used to render rows.
  const locate = (anchorId: string | null): M32ExplorerSelectionLocator => {
    if (anchorId === null) return {state:"unselected", anchor_id:null};
    const offset = filtered.findIndex(a => a.id === anchorId);
    if (offset < 0) return {state:"filtered_out", anchor_id:anchorId};
    return {state:"visible_in_filter", anchor_id:anchorId,
      filtered_ordinal:offset+1, page_index:Math.floor(offset/M32_EXPLORER_PAGE_SIZE),
      ordinal_on_page:offset%M32_EXPLORER_PAGE_SIZE+1};
  };
  return {
    selection_locations: {left:locate(selection.leftAnchorId), right:locate(selection.rightAnchorId)},
    rows: filtered.slice(page * M32_EXPLORER_PAGE_SIZE,
      (page + 1) * M32_EXPLORER_PAGE_SIZE).map(a => ({
        id: a.id,
        label: a.fictional_label ?? "Date non précisée",
        precision: a.time_kind === "approximate" ? a.precision_text : null,
        window_start_text: a.window_start_text ?? null,
        window_end_text: a.window_end_text ?? null,
        calendar_name: a.calendar_name,
        calendar_id: a.calendar_id ?? null,
        status: a.status,
        revision: a.source_revision_id,
      })),
    count: filtered.length, page, pageCount,
    comparison: approved.comparison,
    source_kind: "invented_only", can_write: false,
    source_revision_filter: sourceRevisionId,
    revision_choices,
    status_counts, calendar_name_filter: calendarName, calendar_names,
    calendar_id_filter: calendarId, calendar_ids,
  };
}

/** Presentation of supplied fictional evidence; never a source authentication. */
export function M32AnchorHistoryDetail({history, status}: {
  history: M32AnchorHistoryView; status: M32ExplorerStatus;
}): ReactElement {
  return <div aria-label="Preuve historique fictive">
    {history.kind === "replacement" ? <>
      <p>Filiation explicite : {history.lineage_ids.map((anchorId, index) =>
        <span key={anchorId}>{index > 0 ? " → " : ""}<code>{anchorId}</code></span>)}</p>
      <p>{history.complete ? "Chaîne fournie terminée" : "Filiation fournie incomplète"}</p>
    </> : history.kind === "withdrawal"
      ? <p>Motif de retrait déclaré : <span style={{whiteSpace:"pre-wrap"}}>{history.reason}</span></p>
      : <p>{status === "revoked" ? "Motif de retrait non fourni" : "Filiation non fournie"}</p>}
  </div>;
}

function SyntheticExplorerScenario({
  snapshot, expectedUniverseId, historyEvidence,
}: {
  snapshot: M32ChronologyProjection | null;
  expectedUniverseId: string;
  historyEvidence: readonly M32AnchorHistoryEvidence[];
}): ReactElement {
  const id = useId();
  const [selection, setSelection] = useState<M32ConsultationSelection>(
    EMPTY_M32_CONSULTATION_SELECTION,
  );
  const [query, setQuery] = useState("");
  const [calendarName, setCalendarName] = useState("");
  const [calendarId, setCalendarId] = useState("");
  const [sourceRevisionId, setSourceRevisionId] = useState("");
  const [status, setStatus] = useState<M32ExplorerFilter>("all");
  const [page, setPage] = useState(0);
  const [timeKinds, setTimeKinds] = useState<readonly M32TimeKind[]>(TIME_KINDS);
  let model: M32ExplorerView;
  let history: ReadonlyMap<string, M32AnchorHistoryView>;
  try {
    history = inspectM32AnchorHistory(snapshot, expectedUniverseId, historyEvidence);
    model = deriveM32Explorer(snapshot, expectedUniverseId, selection,
      query, status, page, sourceRevisionId, timeKinds, calendarName, calendarId);
  } catch {
    return <section role="alert" aria-label="Explorateur M3.2 refusé">
      <h2>Exploration refusée</h2>
      <p>Univers, graphe ou sélection incompatibles. Aucune assertion exposée.</p>
    </section>;
  }
  if (snapshot === null) {
    return <section role="status" aria-label="Explorateur M3.2 sans source">
      <h2>Explorateur fictif — aucune donnée fournie</h2>
    </section>;
  }
  const choose = (side: M32ConsultationSide, candidate: string) => {
    setSelection(chooseM32ConsultationAnchor(
      snapshot, expectedUniverseId, selection, side, candidate));
  };
  return <section className="m32-explorer" aria-label="Explorateur M3.2 fictif filtrable">
    <h2>Explorer les assertions fictives</h2>
    <p aria-label="Répartition des statuts de l’univers fictif">
      {model.status_counts.total} assertions fictives validées :
      {" "}{model.status_counts.current} en vigueur,
      {" "}{model.status_counts.revoked} révoquées,
      {" "}{model.status_counts.superseded} remplacées.
      Ces nombres décrivent le graphe fictif complet, pas les résultats filtrés.
    </p>
    <p>Filtrer cette liste ne modifie pas les relations ni les sélections courantes. Les identifiants de révision sont fictifs, non authentifiés.</p>
    <section role="search" aria-label="Recherche dans la chronologie fictive" className="m32-search-controls">
      <label htmlFor={id + "-query"}>Filtrer les événements</label>
    <input id={id + "-query"} type="search" value={query} maxLength={160}
      onChange={event => { setQuery(event.currentTarget.value); setPage(0); }} />
    <label htmlFor={id + "-revision"}>Révision source fictive (identifiant exact)</label>
    <input id={id + "-revision"} type="search"
      list={id + "-revision-suggestions"} value={sourceRevisionId}
      maxLength={256}
      onChange={event => {
        setSourceRevisionId(event.currentTarget.value);
        setPage(0);
      }} />
    <datalist id={id + "-revision-suggestions"}>
      {model.revision_choices.map(choice => <option key={choice.id}
        value={choice.id}
        label={choice.anchor_count + " assertions fictives dont " +
          choice.historical_count + " historiques"} />)}
    </datalist>
    <p>Suggestions issues uniquement des ancres fictives validées ;
      aucune preuve d’appartenance à un roman ou une scène.</p>
    <label htmlFor={id + "-calendar"}>Nom exact du calendrier fictif</label>
    <select id={id + "-calendar"} value={calendarName}
      onChange={event => {
        setCalendarName(event.currentTarget.value);
        setPage(0);
      }}>
      <option value="">Tous les calendriers et dates sans calendrier</option>
      {calendarName !== "" && !model.calendar_names.includes(calendarName) &&
        <option value={calendarName}>{calendarName} (absent)</option>}
      {model.calendar_names.map(name => <option key={name} value={name}>{name}</option>)}
    </select>
    <p>Nom affiché uniquement : aucune identité de calendrier authentifiée.</p>
    <label htmlFor={id + "-calendar-id"}>Identifiant exact du calendrier fictif</label>
    <select id={id + "-calendar-id"} value={calendarId}
      onChange={event => {
        setCalendarId(event.currentTarget.value);
        setPage(0);
      }}>
      <option value="">Tous les identifiants, y compris non renseignés</option>
      {calendarId !== "" && !model.calendar_ids.includes(calendarId) &&
        <option value={calendarId}>{calendarId} (absent)</option>}
      {model.calendar_ids.map(value => <option key={value} value={value}>{value}</option>)}
    </select>
    <p>Identifiants explicitement déclarés dans la fixture ; jamais déduits du nom.</p>
    <label htmlFor={id + "-status"}>Filtre de statut</label>
    <select id={id + "-status"} value={status}
      onChange={event => {
        const value = event.currentTarget.value;
        if (!isStatusPreset(value)) return refused();
        setStatus(value);
        setPage(0);
      }}>
      <option value="all">Tous les événements</option>
      <option value="current">En vigueur seulement</option>
      <option value="historical">Historique seulement</option>
      <option value="revoked">Révoqués seulement</option>
      <option value="superseded">Remplacés seulement</option>
      <option value="current-or-revoked">En vigueur ou révoqués</option>
      <option value="current-or-superseded">En vigueur ou remplacés</option>
      <option value="none">Aucun statut</option>
    </select>
    <fieldset>
      <legend>Types temporels fictifs</legend>
      {TIME_KINDS.map(kind => <label key={kind} htmlFor={id + "-kind-" + kind}>
        <input id={id + "-kind-" + kind} type="checkbox" checked={timeKinds.includes(kind)}
          onChange={event => {
            const checked = event.currentTarget.checked;
            setTimeKinds(previous => checked
              ? TIME_KINDS.filter(k => k === kind || previous.includes(k))
              : previous.filter(k => k !== kind));
            setPage(0);
          }} />
        {TIME_KIND_LABELS[kind]}
      </label>)}
    </fieldset>
    </section>
    <p role="status" aria-label="Résultat du filtrage" aria-atomic="true">
      {model.count} assertions correspondantes — Page {model.page + 1} sur {model.pageCount}
    </p>
    <p role="status" aria-label="Événements choisis" aria-atomic="true">
      Premier : {selection.leftAnchorId ?? "non sélectionné"} ;
      deuxième : {selection.rightAnchorId ?? "non sélectionné"}.
    </p>
    <section aria-label="Localisation des sélections fictives">
      <h3>Localisation dans la liste filtrée</h3>
      <p>Positions de présentation uniquement, sans ordre chronologique ni curseur persistant.</p>
      {(["left","right"] as const).map(side => {
        const location = model.selection_locations[side];
        const label = side === "left" ? "Premier événement" : "Deuxième événement";
        return <div key={side}>
          <p>{label} : {location.state === "unselected" ? "non sélectionné"
            : location.state === "filtered_out" ? <><code>{location.anchor_id}</code> — masqué par les filtres</>
              : <><code>{location.anchor_id}</code> — rang {location.filtered_ordinal},
                page {location.page_index+1}, position {location.ordinal_on_page}</>}</p>
          {location.state === "visible_in_filter" && <button type="button"
            aria-label={"Afficher la page du " + label.toLowerCase()}
            disabled={model.page === location.page_index}
            onClick={() => setPage(location.page_index)}>Afficher la page</button>}
        </div>;
      })}
    </section>
    <ol className="m32-event-list" aria-label="Événements filtrés">{model.rows.map(row => <li
      className="m32-event-row" key={row.id}>
      <code>{row.id}</code> — {row.label} — {row.status === "current"
        ? "En vigueur" : row.status === "revoked" ? "Révoquée (historique)"
          : "Remplacée (historique)"}
      {row.window_start_text !== null && <span> — début déclaré : {row.window_start_text}</span>}
      {row.window_end_text !== null && <span> — fin déclarée : {row.window_end_text}</span>}
      {row.precision !== null && <span> — précision : {row.precision}</span>}
      {row.calendar_name !== null && <span> — calendrier : {row.calendar_name}</span>}
      {row.calendar_id !== null && <span> — ID fictif : <code>{row.calendar_id}</code></span>}
      {row.revision && <span> — révision : <code>{row.revision}</code></span>}
      {row.status !== "current" && <M32AnchorHistoryDetail history={history.get(row.id) ?? {kind:"missing"}} status={row.status} />}
      {row.status === "current" && <>
        {" "}<button type="button" onClick={() => choose("left", row.id)}
          aria-label={"Choisir " + row.id + " comme premier événement"}
          aria-pressed={selection.leftAnchorId === row.id}>
          Premier
        </button>
        {" "}<button type="button" onClick={() => choose("right", row.id)}
          aria-label={"Choisir " + row.id + " comme deuxième événement"}
          aria-pressed={selection.rightAnchorId === row.id}>
          Deuxième
        </button>
      </>}
    </li>)}</ol>
    {model.count === 0 && <p>Aucun événement fictif ne correspond au filtre.</p>}
    <nav className="m32-pagination" aria-label="Pagination des événements fictifs">
      <button type="button" disabled={model.page === 0}
        onClick={() => setPage(model.page - 1)}>Page précédente</button>
      <button type="button" disabled={model.page + 1 >= model.pageCount}
        onClick={() => setPage(model.page + 1)}>Page suivante</button>
    </nav>
    {model.comparison !== null && <section className="m32-proof" aria-label="Résumé de justification de comparaison">
      <h3>Justification des événements sélectionnés</h3>
      <p>Relation : {model.comparison.relation === "before" ? "Avant"
        : model.comparison.relation === "after" ? "Après"
          : model.comparison.relation === "same" ? "Identique" : "Indéterminée"}</p>
      {model.comparison.witness.length > 0
        ? <ol className="m32-proof-steps" aria-label="Chaîne de précédence sélectionnée">
          {model.comparison.witness.map((w, idx) => <li key={w.precedence_id}>
            Étape {idx + 1} : <code>{w.before_anchor_id}</code> vers
            {" "}<code>{w.after_anchor_id}</code> —
            {" "}<code>{w.precedence_id}</code> — motif : {w.human_reason}
          </li>)}
        </ol>
        : <p>Aucune chaîne de précédences humaines justificatives.</p>}
    </section>}
    <M32ChronologyConsultation
      expectedUniverseId={expectedUniverseId}
      snapshot={snapshot}
      selection={selection}
      onSelectionChange={setSelection}
    />
    <p>Filtre par identifiant exact de révision : aucun rattachement à une scène ou à un roman n’est inféré. Exploration uniquement en mémoire fictive, sans persistance.</p>
  </section>;
}

/** React key drops ALL explorer-local state when the caller changes toy scenarios.
 * The key is not a source hash or an authorization token.
 */
export default function M32SyntheticEventExplorer({
  scenarioKey, expectedUniverseId, snapshot, historyEvidence = [],
}: {
  scenarioKey: string;
  expectedUniverseId: string;
  snapshot: M32ChronologyProjection | null;
  historyEvidence?: readonly M32AnchorHistoryEvidence[];
}): ReactElement {
  return <SyntheticExplorerScenario key={scenarioKey}
    snapshot={snapshot} expectedUniverseId={expectedUniverseId} historyEvidence={historyEvidence} />;
}
