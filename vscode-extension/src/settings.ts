// settings.ts — 設定のページ（webview）。API キー・Zotero・手元の AI と SSCI リストを、ファイルを開かずに設定する。
// キーはこのマシンの設定（~/.config/refolio/env。Octavo・Refolio と共有）に、ワークスペースの .env に値があるものは .env に。
//
// 読むのも書くのも `priorwork settings`。キーの値はページに出さず（CLI も返さない）、書くときは標準入力で渡す。
import * as vscode from 'vscode';
import { DoctorCheck, DoctorReport, runJson, SettingItem, SettingsReport } from './cli';
import { Model } from './model';

export interface SettingsActions {
    busy<T>(title: string, task: (opts: { token: vscode.CancellationToken; onOutput: (s: string) => void }) => Promise<T>): Thenable<T>;
    fail(e: unknown): void;
}

/** 秘密の欄は undefined（触っていない）と ''（消す）を区別する。JSON では undefined のキーは落ちる。 */
type Values = Record<string, string>;

/** チェックボックスで見せる設定（入れると 1、外すと消す）。 */
const FLAGS = new Set(['ZOTERO_WRITE']);
/** ワークスペースごとに決める設定（.env に置き、「このマシンの設定に移す」の対象にしない）。 */
const WORKSPACE_ONLY = new Set(['ZOTERO_WRITE', 'PRIORWORK_CARD_WORKERS', 'PRIORWORK_CARD_MODEL']);

type Msg =
    | { type: 'save'; values: Values }
    | { type: 'check'; values: Values }
    | { type: 'importSsci'; values: Values }
    | { type: 'importScie'; values: Values }
    | { type: 'moveToMachine'; values: Values };

function esc(s: unknown): string {
    return String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c] as string));
}

export class SettingsPanel implements vscode.Disposable {
    private panel?: vscode.WebviewPanel;
    private checks?: DoctorCheck[];
    private busyNow = false;

    constructor(private readonly context: vscode.ExtensionContext, private readonly model: Model,
                private readonly actions: SettingsActions) {}

    dispose(): void {
        this.panel?.dispose();
    }

    async show(): Promise<void> {
        if (!this.panel) {
            this.panel = vscode.window.createWebviewPanel('priorwork.settings', vscode.l10n.t('Priorwork Settings'),
                vscode.ViewColumn.Active, {
                    enableScripts: true,
                    localResourceRoots: [vscode.Uri.joinPath(this.context.extensionUri, 'media')],
                });
            this.panel.iconPath = vscode.Uri.joinPath(this.context.extensionUri, 'media', 'icon.png');
            this.panel.onDidDispose(() => { this.panel = undefined; this.checks = undefined; });
            this.panel.webview.onDidReceiveMessage((m: Msg) => { void this.onMessage(m); });
        } else {
            this.panel.reveal();
        }
        await this.render();
    }

    private async onMessage(m: Msg): Promise<void> {
        if (this.busyNow) {
            return;
        }
        this.busyNow = true;
        try {
            if (Object.keys(m.values).length && !await this.save(m.values)) {
                return;
            }
            if (m.type === 'save' && Object.keys(m.values).length) {
                vscode.window.setStatusBarMessage(vscode.l10n.t('Priorwork: saved the settings.'), 4000);
            } else if (m.type === 'check') {
                const r = await this.actions.busy(vscode.l10n.t('checking the connections'),
                    (o) => runJson<DoctorReport>(this.model.root, ['doctor', '--online'], o));
                this.checks = r.checks;
            } else if (m.type === 'importSsci') {
                await this.importSsci();
            } else if (m.type === 'importScie') {
                await this.importScie();
            } else if (m.type === 'moveToMachine') {
                const r = await runJson<SettingsReport>(this.model.root, ['settings', '--move-to-machine']);
                this.model.refresh();
                const left = r.items.filter((i) => i.source === 'workspace' && !WORKSPACE_ONLY.has(i.key)).map((i) => i.key);
                void (left.length
                    ? vscode.window.showWarningMessage(vscode.l10n.t('Priorwork: not moved, because this computer\'s settings have another value: {0}. Remove one of them here.', left.join(', ')))
                    : vscode.window.showInformationMessage(vscode.l10n.t('Priorwork: moved the keys to this computer\'s settings ({0}).', r.machine ?? '')));
            }
        } catch (e) {
            this.actions.fail(e);
        } finally {
            this.busyNow = false;
        }
        await this.render();
    }

    private async save(values: Values): Promise<boolean> {
        try {
            await runJson(this.model.root, ['settings', '--stdin'], { input: JSON.stringify(values) });
            this.model.refresh();
            return true;
        } catch (e) {
            this.actions.fail(e);
            return false;
        }
    }

    private async importScie(): Promise<void> {
        const picked = await vscode.window.showOpenDialog({
            canSelectMany: false,
            filters: { CSV: ['csv'] },
            openLabel: vscode.l10n.t('Import'),
            title: vscode.l10n.t('The SCIE list downloaded from the Master Journal List (CSV)'),
        });
        if (!picked?.length) {
            return;
        }
        const r = await runJson<SettingsReport>(this.model.root, ['settings', '--import-scie', picked[0].fsPath]);
        this.model.refresh();
        void vscode.window.showInformationMessage(vscode.l10n.t('Priorwork: imported the SCIE list ({0} journals).',
                                                                r.scie?.journals ?? 0));
    }

    private async importSsci(): Promise<void> {
        const picked = await vscode.window.showOpenDialog({
            canSelectMany: false,
            filters: { CSV: ['csv'] },
            openLabel: vscode.l10n.t('Import'),
            title: vscode.l10n.t('The SSCI list downloaded from the Master Journal List (CSV)'),
        });
        if (!picked?.length) {
            return;
        }
        const r = await runJson<SettingsReport>(this.model.root, ['settings', '--import-ssci', picked[0].fsPath]);
        this.model.refresh();
        void vscode.window.showInformationMessage(vscode.l10n.t('Priorwork: imported the SSCI list ({0} journals).',
                                                                r.ssci.journals));
    }

    private async render(): Promise<void> {
        if (!this.panel) {
            return;
        }
        if (!this.model.root) {
            this.panel.webview.html = this.page(`<p>${esc(vscode.l10n.t('Open a Priorwork workspace folder first.'))}</p>`);
            return;
        }
        try {
            const r = await runJson<SettingsReport>(this.model.root, ['settings']);
            this.panel.webview.html = this.page(this.body(r));
        } catch (e) {
            this.panel.webview.html = this.page(`<p class="error">${esc(e instanceof Error ? e.message : e)}</p>`);
        }
    }

    private body(r: SettingsReport): string {
        const L = vscode.l10n;
        const items = new Map(r.items.map((i) => [i.key, i]));
        const labels: Record<string, string> = {
            SEMANTIC_SCHOLAR_API_KEY: L.t('API key'),
            OPENALEX_API_KEY: L.t('API key'),
            OPENALEX_MAILTO: L.t('Your email address (sent with requests, as OpenAlex asks)'),
            NCBI_API_KEY: L.t('API key'),
            ZOTERO_API_KEY: L.t('API key'),
            ZOTERO_USER_ID: L.t('User ID ("Your user ID for use in API calls" on the same page)'),
            ZOTERO_WRITE: L.t('Let Priorwork add the included papers to the survey\'s collection (the key then needs "Allow write access" too)'),
            ZOTERO_DATA_DIR: L.t('Zotero\'s data folder, if Zotero runs on this computer (default: ~/Zotero)'),
            ZOTERO_WEBDAV_URL: L.t('URL of the folder that holds the PDF zips (the URL set in Zotero, plus zotero/)'),
            ZOTERO_WEBDAV_USER: L.t('User name'),
            ZOTERO_WEBDAV_PASSWORD: L.t('Password (an app password with read-only access is safer)'),
            PRIORWORK_AI_URL: L.t('Address of the server (for Ollama: http://localhost:11434/v1)'),
            PRIORWORK_AI_MODEL: L.t('Vision model (for example qwen2.5vl:7b)'),
            PRIORWORK_CARD_WORKERS: L.t('Cards filled in at once'),
            PRIORWORK_CARD_MODEL: L.t('Model of the subagents'),
        };
        const choiceLabels: Record<string, string> = {
            'PRIORWORK_CARD_WORKERS=1': L.t('1 — one paper after another (default)'),
            'PRIORWORK_CARD_WORKERS=2': L.t('2 at once'),
            'PRIORWORK_CARD_WORKERS=3': L.t('3 at once'),
            'PRIORWORK_CARD_WORKERS=4': L.t('4 at once'),
            'PRIORWORK_CARD_MODEL=same': L.t('The agent\'s own model (default)'),
            'PRIORWORK_CARD_MODEL=sonnet': L.t('Sonnet (cheaper; check the cards it writes)'),
        };
        const link = (url: string, text: string): string => `<a href="${esc(url)}">${esc(text)}</a>`;
        const groups: { title: string; note: string; keys: string[] }[] = [
            { title: 'Semantic Scholar',
              note: L.t('Recommended. Searches work without a key, but often fail on the rate limit.') + ' '
                  + link('https://www.semanticscholar.org/product/api#api-key-form', L.t('Request a free API key')),
              keys: ['SEMANTIC_SCHOLAR_API_KEY'] },
            { title: 'OpenAlex',
              note: L.t('Optional. Used to verify DOIs and journals; works without a key, with a daily usage cap.'),
              keys: ['OPENALEX_API_KEY', 'OPENALEX_MAILTO'] },
            { title: 'PubMed',
              note: L.t('Optional, for medical surveys. PubMed works without a key, at 3 requests a second; a free NCBI key allows 10.') + ' '
                  + link('https://www.ncbi.nlm.nih.gov/account/settings/', L.t('Create a key in your NCBI account')),
              keys: ['NCBI_API_KEY'] },
            { title: 'Zotero',
              note: L.t('Optional: shows which included papers are in Zotero and gets full texts from the PDFs attached there. Read only, unless you let Priorwork add the included papers to the collection you link to the survey (it never changes or deletes your items, and can undo what it added).') + ' '
                  + L.t('Allowed to write, it also attaches the text it recognises from a scanned PDF to that paper (_ocr.md), so the PDF is not read by OCR again.') + ' '
                  + link('https://www.zotero.org/settings/keys', L.t('Create a key with only "Allow library access"')),
              keys: ['ZOTERO_API_KEY', 'ZOTERO_USER_ID', 'ZOTERO_WRITE', 'ZOTERO_DATA_DIR'] },
            { title: L.t('Zotero file sync through WebDAV'),
              note: L.t('Only if Zotero syncs its files through WebDAV (Nextcloud and the like).'),
              keys: ['ZOTERO_WEBDAV_URL', 'ZOTERO_WEBDAV_USER', 'ZOTERO_WEBDAV_PASSWORD'] },
            { title: L.t('Local AI for scanned PDFs'),
              note: L.t('Optional. Scanned PDFs are read by Refolio (pip install "priorwork[ocr]", then refolio setup --ocr). A vision model on a server on this computer (Ollama, LM Studio and the like, the same one Octavo uses) reads the pages its OCR cannot. No API key is used.'),
              keys: ['PRIORWORK_AI_URL', 'PRIORWORK_AI_MODEL'] },
            { title: L.t('Filling in the cards'),
              note: L.t('For this workspace. With 2 or more, the agent fetches the full texts first and hands the papers, 5 at a time, to that many subagents at once: much faster, but it uses up your usage limit faster too. Cards are saved as each group comes back, so if the work stops, "carry on" goes on with the empty ones. You can also just tell the agent "in parallel" or "one by one" for one survey.'),
              keys: ['PRIORWORK_CARD_WORKERS', 'PRIORWORK_CARD_MODEL'] },
        ];
        const field = (i: SettingItem): string => {
            const from = i.source === 'workspace' && !WORKSPACE_ONLY.has(i.key)
                ? ` <span class="muted">(${esc(L.t('from this workspace\'s .env'))})</span>` : '';
            const label = `<span>${esc(labels[i.key] ?? i.key)} <code>${esc(i.key)}</code>${from}</span>`;
            if (FLAGS.has(i.key)) {
                const on = /^(1|true|yes|on)$/i.test(i.value.trim());
                return `<label class="field flag"><input type="checkbox" data-key="${esc(i.key)}" data-flag="1"
                          data-original="${on ? '1' : ''}" ${on ? 'checked' : ''}>${label}</label>`;
            }
            if (i.choices) {   // 未設定は最初の選択肢（既定）として見せる
                const current = i.value || i.choices[0];
                return `<label class="field">${label}<select data-key="${esc(i.key)}" data-original="${esc(current)}">
                          ${i.choices.map((c) => `<option value="${esc(c)}"${c === current ? ' selected' : ''}>${esc(choiceLabels[`${i.key}=${c}`] ?? c)}</option>`).join('')}
                        </select></label>`;
            }
            if (!i.secret) {
                return `<label class="field">${label}<input type="text" data-key="${esc(i.key)}"
                          data-original="${esc(i.value)}" value="${esc(i.value)}" spellcheck="false"></label>`;
            }
            const placeholder = i.set ? L.t('Set — type a new one to replace it') : L.t('Not set');
            return `<label class="field">${label}<span class="secret">
                      <input type="password" data-key="${esc(i.key)}" data-secret="1" placeholder="${esc(placeholder)}"
                             autocomplete="off" spellcheck="false">
                      ${i.set ? `<button data-remove="${esc(i.key)}" data-removed="${esc(L.t('Removed when you save'))}">${esc(L.t('Remove'))}</button>` : ''}</span></label>`;
        };
        const sections = groups.map((g) => `
          <section class="group"><h2>${esc(g.title)}</h2><p class="muted">${g.note}</p>
            ${g.keys.map((k) => items.get(k)).filter((i): i is SettingItem => Boolean(i)).map(field).join('')}
          </section>`).join('');
        const ssci = r.ssci.file
            ? `<p>✅ ${esc(L.t('{0} ({1} journals)', r.ssci.file, r.ssci.journals))}</p>`
            : `<p class="warning">${esc(L.t('Not set, so the SSCI status is guessed from a built-in list of about 100 major journals (🟡).'))}</p>`;
        const icon = { ok: '✅', warn: '⚠️', ng: '❌' };
        const checks = this.checks ? `
          <section class="group"><h2>${esc(L.t('Diagnosis'))}</h2>
            <ul class="checks">${this.checks.map((c) =>
                `<li class="c-${c.level}">${icon[c.level]} <b>${esc(c.name)}</b>: ${esc(c.message)}</li>`).join('')}</ul>
          </section>` : '';
        return `
        <h1>${esc(L.t('Priorwork Settings'))}</h1>
        <p class="muted">${esc(r.machine
            ? L.t('Saved for this whole computer in {0}, shared by every workspace, Octavo and Refolio (readable only by you). A value in the workspace\'s .env wins over it. Keys are never shown here.', r.machine)
            : L.t('Saved in .env in the workspace, which is kept out of Git. Keys are never shown here.'))}</p>
        ${r.items.some((i) => i.source === 'workspace' && !WORKSPACE_ONLY.has(i.key)) ? `
          <p class="warning">${esc(L.t('Some keys are in this workspace\'s .env, so other workspaces, Octavo and Refolio do not see them.'))}
            <button data-action="moveToMachine">${esc(L.t('Move to This Computer\'s Settings'))}</button></p>` : ''}
        ${sections}
        <section class="group"><h2>${esc(L.t('SSCI journal list'))}</h2>
          <p class="muted">${esc(L.t('Only Clarivate\'s Master Journal List settles whether a journal is in the SSCI. Download the SSCI list there as CSV and import it.'))}
             ${link('https://mjl.clarivate.com/', 'Master Journal List')}</p>
          ${ssci}
          <button data-action="importSsci">${esc(L.t('Import the SSCI List (CSV)…'))}</button>
        </section>
        <section class="group"><h2>${esc(L.t('SCIE journal list'))}</h2>
          <p class="muted">${esc(L.t('Optional, for medical surveys, which also show whether PubMed has indexed each paper for MEDLINE. Download the SCIE list as CSV from the same site and import it.'))}
             ${link('https://mjl.clarivate.com/', 'Master Journal List')}</p>
          ${r.scie?.file ? `<p>✅ ${esc(L.t('{0} ({1} journals)', r.scie.file, r.scie.journals))}</p>` : ''}
          <button data-action="importScie">${esc(L.t('Import the SCIE List (CSV)…'))}</button>
        </section>
        <div class="actions">
          <button class="include" data-action="save">${esc(L.t('Save'))} <kbd>Ctrl+S</kbd></button>
          <button data-action="check">${esc(L.t('Save and Check the Connections'))}</button>
          <span class="unsaved">● ${esc(L.t('Unsaved changes'))}</span>
        </div>
        ${checks}`;
    }

    private page(body: string): string {
        const webview = this.panel!.webview;
        const media = (f: string): vscode.Uri => webview.asWebviewUri(vscode.Uri.joinPath(this.context.extensionUri, 'media', f));
        const nonce = [...Array(24)].map(() => Math.floor(Math.random() * 36).toString(36)).join('');
        return `<!DOCTYPE html>
<html lang="${vscode.env.language}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src ${webview.cspSource}; script-src 'nonce-${nonce}';">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="${media('paper.css')}">
</head>
<body class="settings">
${body}
<script nonce="${nonce}" src="${media('settings.js')}"></script>
</body>
</html>`;
    }
}
