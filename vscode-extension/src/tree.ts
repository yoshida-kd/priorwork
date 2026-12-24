// tree.ts — サイドバーの「サーベイ」。サーベイ → 次にやること・採否ごとの論文。
//
// 中身はぜんぶ CLI から取る（model.ts 経由）: 一覧 `priorwork status --json`、
// 次にやること `priorwork status SURVEY --json`、論文 `priorwork list SURVEY --json`。
import * as vscode from 'vscode';
import { Entry, NextStep, OctavoRequest, Status, SurveySummary } from './cli';
import { Model } from './model';

export type Node =
    | { kind: 'survey'; survey: SurveySummary; dup?: boolean }
    | { kind: 'steps'; survey: SurveySummary }
    | { kind: 'zotero'; survey: SurveySummary; ready?: boolean }
    | { kind: 'archive'; surveys: SurveySummary[] }
    | { kind: 'requests'; requests: OctavoRequest[] }
    | { kind: 'request'; request: OctavoRequest }
    | { kind: 'archived'; survey: SurveySummary }
    | { kind: 'step'; survey: SurveySummary; step: NextStep }
    | { kind: 'group'; survey: SurveySummary; status: Status; count: number }
    | { kind: 'paper'; survey: SurveySummary; entry: Entry }
    | { kind: 'message'; label: string; icon?: string; command?: vscode.Command; tooltip?: string };

const GROUP_ORDER: Status[] = ['candidate', 'maybe', 'included', 'excluded'];

export function groupLabel(status: Status): string {
    switch (status) {
        case 'candidate': return vscode.l10n.t('To screen');
        case 'maybe': return vscode.l10n.t('Maybe');
        case 'included': return vscode.l10n.t('Included');
        case 'excluded': return vscode.l10n.t('Excluded');
    }
}

export function statusIcon(status: Status): vscode.ThemeIcon {
    switch (status) {
        case 'candidate': return new vscode.ThemeIcon('circle-large-outline');
        case 'maybe': return new vscode.ThemeIcon('question', new vscode.ThemeColor('list.warningForeground'));
        case 'included': return new vscode.ThemeIcon('pass-filled', new vscode.ThemeColor('testing.iconPassed'));
        case 'excluded': return new vscode.ThemeIcon('circle-slash', new vscode.ThemeColor('disabledForeground'));
    }
}

const STEP_ICON: Record<string, string> = {
    scope: 'settings', search: 'search', screen: 'checklist', snowball: 'references', zotero: 'library',
    fill: 'edit', draft: 'book', advice: 'comment-discussion', complete: 'diff-added', manuscript_changed: 'warning', wait_zotero: 'debug-pause', check: 'pass',
    export: 'open-preview', audit: 'verified',
};

/** 姓が 2 語以上の著者は "姓, 名" の形で来る（"Audinet de Pieuchon, Nicolas"）。"Lucas, Jr." の後ろは名ではない。 */
function lastFirst(a: string): [string, string] | undefined {
    const [last, first, ...rest] = a.split(',').map((x) => x.trim());
    return last && first && !rest.length && !/^(jr|sr|ii|iii|iv)\.?$/i.test(first) ? [last, first] : undefined;
}

function surname(a: string): string {
    return lastFirst(a)?.[0] ?? a.replace(/,/g, ' ').trim().split(/\s+/).pop() ?? '';
}

/** 著者名を「名 姓」の並びで。 */
export function displayName(a: string): string {
    const x = lastFirst(a);
    return x ? `${x[1]} ${x[0]}` : a;
}

/** 'Card & Krueger (1994)' の形。 */
export function authorYear(e: Entry): string {
    const names = e.record.authors.map((a) => surname(a)).filter(Boolean);
    const who = names.length === 0 ? 'Unknown'
        : names.length === 1 ? names[0]
            : names.length === 2 ? `${names[0]} & ${names[1]}` : `${names[0]} et al.`;
    return `${who} (${e.record.year ?? 'n.d.'})`;
}

export function surveyDescription(s: SurveySummary): string {
    const c = s.counts;
    const parts = [];
    if (c.candidate + c.maybe) {
        parts.push(vscode.l10n.t('{0} to screen', c.candidate + c.maybe));
    }
    parts.push(vscode.l10n.t('{0} included', c.included));
    return parts.join(' · ');
}

/** 同じテーマのサーベイを見分ける部分（日付を除いた名前。例: make_or_buy_v2）。 */
export function surveyTag(s: SurveySummary): string {
    return s.name.replace(/^\d{8}_/, '');
}

/** やり直しの版（v2 以降だけ。1 版目は何も付けない） */
function versionTag(s: SurveySummary): string {
    return (s.version ?? 1) > 1 ? `v${s.version} · ` : '';
}

export class SurveyTree implements vscode.TreeDataProvider<Node>, vscode.Disposable {
    private readonly changed = new vscode.EventEmitter<Node | undefined>();
    readonly onDidChangeTreeData = this.changed.event;
    private readonly sub: vscode.Disposable;
    /** 次にやることの読み込みに一度失敗し、自動でやり直したサーベイ（2度目の失敗で「再読み込み」を出す） */
    private readonly retried = new Set<string>();

    constructor(private readonly model: Model) {
        this.sub = model.onDidChange(() => {
            this.retried.clear();
            this.changed.fire(undefined);
        });
    }

    dispose(): void {
        this.sub.dispose();
        this.changed.dispose();
    }

    async getChildren(node?: Node): Promise<Node[]> {
        if (!node) {
            const ws = await this.model.workspace();
            if (!ws) {
                const err = this.model.lastError;
                if (!this.model.root || !err) {
                    return [];                         // viewsWelcome が出る
                }
                return [
                    { kind: 'message', label: err, icon: 'error' },
                    { kind: 'message', label: vscode.l10n.t('Set up the Python environment (.venv)'), icon: 'package',
                      command: { command: 'priorwork.setupEnvironment', title: '' } },
                    { kind: 'message', label: vscode.l10n.t('Show the output'), icon: 'output',
                      command: { command: 'priorwork.showOutput', title: '' } },
                ];
            }
            const rows: Node[] = [];
            if (ws.git && !ws.git.remote) {   // 古い CLI は git を返さない
                rows.push({ kind: 'message', label: vscode.l10n.t('Not on GitHub yet — publish it as a private repository'),
                            icon: 'github', command: { command: 'priorwork.publish', title: '' } });
            }
            if (ws.sync) {
                rows.push({ kind: 'message', label: vscode.l10n.t('AGENTS.md and the skills are out of date — update them'),
                            icon: 'warning', command: { command: 'priorwork.sync', title: '' } });
            }
            if (ws.requests?.length) {   // Octavo からの依頼（古い CLI は返さない）
                rows.push({ kind: 'requests', requests: ws.requests });
            }
            const topics = new Map<string, number>();
            for (const s of ws.surveys) {
                topics.set(s.topic.trim(), (topics.get(s.topic.trim()) ?? 0) + 1);
            }
            rows.push(...ws.surveys.map((s): Node => ({ kind: 'survey', survey: s, dup: (topics.get(s.topic.trim()) ?? 0) > 1 })));
            // サーベイはそれぞれのブランチで進み、PR のマージで main に入る。見ているブランチと、ほかのブランチのサーベイを示す
            const checkout: vscode.Command = { command: 'git.checkout', title: '' };
            if (ws.git?.branch && ws.git.other_surveys !== undefined && !['main', 'master'].includes(ws.git.branch)) {
                rows.push({ kind: 'message', label: vscode.l10n.t('On the branch {0}', ws.git.branch), icon: 'git-branch',
                            command: checkout, tooltip: vscode.l10n.t('Switch branches') });
            }
            if (ws.git?.other_surveys?.length) {
                rows.push({ kind: 'message', icon: 'git-pull-request', command: checkout,
                            label: vscode.l10n.t('{0} more on other branches (waiting to be merged)', ws.git.other_surveys.length),
                            tooltip: ws.git.other_surveys.join('\n') + '\n\n' + vscode.l10n.t('Switch branches') });
            }
            for (const w of ws.git?.worktrees ?? []) {
                rows.push({ kind: 'message', icon: 'window', label: vscode.l10n.t('{0} (in its own folder)', w.branch || w.name),
                            tooltip: vscode.l10n.t('Open {0} in a new window', w.path),
                            command: { command: 'vscode.openFolder', title: '', arguments: [vscode.Uri.file(w.path), { forceNewWindow: true }] } });
            }
            if (ws.archived?.length) {
                rows.push({ kind: 'archive', surveys: ws.archived });
            }
            return rows;
        }
        if (node.kind === 'archive') {
            return node.surveys.map((s): Node => ({ kind: 'archived', survey: s }));
        }
        if (node.kind === 'requests') {
            return node.requests.map((request): Node => ({ kind: 'request', request }));
        }
        if (node.kind === 'survey') {
            const rows: Node[] = [{ kind: 'steps', survey: node.survey },
                { kind: 'zotero', survey: node.survey, ready: !!(await this.model.workspace())?.zotero }];
            for (const status of GROUP_ORDER) {
                const count = node.survey.counts[status];
                if (count) {
                    rows.push({ kind: 'group', survey: node.survey, status, count });
                }
            }
            return rows;
        }
        if (node.kind === 'steps') {
            try {
                const d = await this.model.detail(node.survey.name);
                this.retried.delete(node.survey.name);
                return d.next.map((step): Node => ({ kind: 'step', survey: node.survey, step }));
            } catch (e) {
                // 一時的な失敗（同時に走った CLI・Zotero の待ち）が多いので、一度は自動でやり直す
                if (!this.retried.has(node.survey.name)) {
                    this.retried.add(node.survey.name);
                    setTimeout(() => this.changed.fire(node), 3000);
                    return [{ kind: 'message', label: vscode.l10n.t('Could not read the next steps; trying again…'), icon: 'sync~spin' }];
                }
                return [
                    { kind: 'message', label: e instanceof Error ? e.message : String(e), icon: 'error' },
                    { kind: 'message', label: vscode.l10n.t('Reload'), icon: 'refresh',
                      command: { command: 'priorwork.refresh', title: '' } },
                    { kind: 'message', label: vscode.l10n.t('Show the output'), icon: 'output',
                      command: { command: 'priorwork.showOutput', title: '' } },
                ];
            }
        }
        if (node.kind === 'group') {
            try {
                const papers = await this.model.papers(node.survey.name);
                return papers.filter((e) => e.status === node.status)
                    .map((entry): Node => ({ kind: 'paper', survey: node.survey, entry }));
            } catch (e) {
                return [{ kind: 'message', label: e instanceof Error ? e.message : String(e), icon: 'error' }];
            }
        }
        return [];
    }

    getTreeItem(node: Node): vscode.TreeItem {
        const C = vscode.TreeItemCollapsibleState;
        switch (node.kind) {
            case 'survey': {
                // 最初はたたんでおく（サーベイが並ぶと見にくい）。開いた・閉じたは id ごとに VS Code が覚える
                const it = new vscode.TreeItem(node.survey.topic, C.Collapsed);
                it.id = `survey:${node.survey.name}`;
                // 同じテーマが並ぶとき（やり直したときなど）は、名前で見分けられるようにする
                it.description = versionTag(node.survey)
                    + (node.dup ? `${surveyTag(node.survey)} · ${node.survey.created} · ` : '')
                    + surveyDescription(node.survey);
                it.iconPath = new vscode.ThemeIcon('book');
                it.contextValue = 'priorwork.survey';
                it.tooltip = new vscode.MarkdownString(
                    `**${node.survey.topic}**\n\n${node.survey.name} · ${node.survey.depth} · ${node.survey.lang}\n\n`
                    + vscode.l10n.t('searches: {0}', node.survey.searches));
                return it;
            }
            case 'zotero': {
                const coll = node.survey.zotero_collection;
                if (node.ready === false) {
                    // Zotero の連携が無いと結び付けられない。行は出して、設定へ案内する
                    const it = new vscode.TreeItem(vscode.l10n.t('Zotero: not set up'), C.None);
                    it.id = `zotero:${node.survey.name}`;
                    it.iconPath = new vscode.ThemeIcon('library');
                    it.description = coll ? coll.name : '';
                    it.tooltip = vscode.l10n.t('Set up Zotero to link a collection: the agent then reads its PDFs first, and checks that every included paper is in it');
                    it.command = { command: 'priorwork.openSettings', title: '' };
                    return it;
                }
                const it = new vscode.TreeItem(coll ? `Zotero: ${coll.name}` : vscode.l10n.t('Link a Zotero collection…'), C.None);
                it.id = `zotero:${node.survey.name}`;
                it.iconPath = new vscode.ThemeIcon('library');
                it.tooltip = coll ? vscode.l10n.t('Linked to the Zotero collection "{0}". Click to change it.', coll.name)
                    : vscode.l10n.t('Papers you put in a Zotero collection can be read first and registered as candidates');
                it.command = { command: 'priorwork.zoteroCollection', title: '', arguments: [node] };
                return it;
            }
            case 'archive': {
                const it = new vscode.TreeItem(vscode.l10n.t('Archived'), C.Collapsed);
                it.id = 'archive';
                it.description = String(node.surveys.length);
                it.iconPath = new vscode.ThemeIcon('archive');
                return it;
            }
            case 'requests': {
                const it = new vscode.TreeItem(vscode.l10n.t('Requests from Octavo'), C.Expanded);
                it.id = 'requests';
                it.description = String(node.requests.length);
                it.iconPath = new vscode.ThemeIcon('inbox', new vscode.ThemeColor('list.warningForeground'));
                return it;
            }
            case 'request': {
                const r = node.request;
                const text = (r.text ?? '').replace(/\s+/g, ' ').trim();
                const it = new vscode.TreeItem(text.length > 60 ? text.slice(0, 59) + '…' : text || r.id, C.None);
                it.id = `request:${r.id}`;
                it.description = [r.project?.split(/[\\/]/).pop(), (r.created_at ?? '').slice(0, 10)].filter(Boolean).join(' · ');
                it.iconPath = new vscode.ThemeIcon('mail');
                it.tooltip = new vscode.MarkdownString().appendText(`${r.id}\n\n${r.text ?? ''}`);
                it.command = { command: 'priorwork.openRequest', title: '', arguments: [r] };
                return it;
            }
            case 'archived': {
                const it = new vscode.TreeItem(node.survey.topic, C.None);
                it.id = `archived:${node.survey.name}`;
                it.description = `${surveyTag(node.survey)} · ${node.survey.created}`;
                it.iconPath = new vscode.ThemeIcon('book', new vscode.ThemeColor('disabledForeground'));
                it.contextValue = 'priorwork.survey.archived';
                it.tooltip = `${node.survey.name}\n` + vscode.l10n.t('Archived on {0}', (node.survey.archived ?? '').slice(0, 10));
                it.command = { command: 'priorwork.openReport', title: '', arguments: [node] };
                return it;
            }
            case 'steps': {
                const it = new vscode.TreeItem(vscode.l10n.t('Next steps'), C.Collapsed);
                it.id = `steps:${node.survey.name}`;
                it.iconPath = new vscode.ThemeIcon('list-ordered');
                return it;
            }
            case 'step': {
                const it = new vscode.TreeItem(node.step.text, C.None);
                it.iconPath = new vscode.ThemeIcon(STEP_ICON[node.step.id] ?? 'arrow-right');
                it.tooltip = `priorwork ${node.step.args.join(' ')}`;
                it.command = { command: 'priorwork.runStep', title: node.step.text, arguments: [node.survey, node.step] };
                return it;
            }
            case 'group': {
                const it = new vscode.TreeItem(groupLabel(node.status),
                    node.status === 'candidate' ? C.Expanded : C.Collapsed);
                it.id = `group:${node.survey.name}:${node.status}`;
                it.description = String(node.count);
                it.iconPath = statusIcon(node.status);
                return it;
            }
            case 'paper': {
                const e = node.entry;
                const it = new vscode.TreeItem(`#${e.number} ${authorYear(e)}`, C.None);
                it.id = `paper:${node.survey.name}:${e.key}`;
                it.description = (e.record.warnings.length ? '⚠️ ' : '') + e.record.title;
                it.iconPath = statusIcon(e.status);
                it.contextValue = `priorwork.paper.${e.status}`;
                const md = new vscode.MarkdownString(undefined, true);
                md.appendMarkdown(`**${escapeMd(e.record.title)}**\n\n`);
                md.appendMarkdown(`${escapeMd(e.record.authors.slice(0, 6).map(displayName).join(', '))}\n\n`);
                md.appendMarkdown(`*${escapeMd(e.record.journal_name || 'N/A')}* (${e.record.year ?? 'n.d.'}) · `
                    + vscode.l10n.t('cited by {0}', e.record.citation_count) + '\n\n');
                for (const w of e.record.warnings) {
                    md.appendMarkdown(`⚠️ ${escapeMd(w)}\n\n`);
                }
                if (e.reason) {
                    md.appendMarkdown(`${vscode.l10n.t('Reason')}: ${escapeMd(e.reason)}\n\n`);
                }
                it.tooltip = md;
                it.command = { command: 'priorwork.openPaper', title: '', arguments: [node.survey.name, e.number] };
                return it;
            }
            case 'message': {
                const it = new vscode.TreeItem(node.label, C.None);
                it.iconPath = node.icon ? new vscode.ThemeIcon(node.icon) : undefined;
                it.command = node.command;
                it.tooltip = node.tooltip ?? node.label;
                return it;
            }
        }
    }
}

function escapeMd(s: string): string {
    return s.replace(/[\\`*_{}[\]()#+\-.!|<>]/g, '\\$&');
}
