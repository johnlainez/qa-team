# Playwright + TypeScript POM framework blueprint

## Folder structure

```
03-automation/
├── .env.example              # BASE_URL, ADMIN_EMAIL, ADMIN_PASSWORD (no real values)
├── .gitignore                # node_modules, .env, .auth, test-results, playwright-report, blob-report
├── package.json
├── tsconfig.json
├── playwright.config.ts
├── eslint.config.mjs
├── .prettierrc
├── README.md
├── AUTOMATION_PLAN.md
├── reports/                  # Automation Execution Reports (.xlsx + .docx) per run
├── docs/
│   ├── TEST_MAPPING.md       # TC ID → spec → test title
│   └── CHANGELOG.md          # fixes made after the user reported errors
├── src/
│   ├── pages/
│   │   ├── BasePage.ts
│   │   ├── LoginPage.ts
│   │   ├── DashboardPage.ts
│   │   └── <module>/         # one folder per sidebar module
│   │       ├── <Module>ListPage.ts
│   │       └── <Module>FormPage.ts
│   ├── components/
│   │   ├── Sidebar.ts
│   │   ├── DataTable.ts
│   │   ├── ConfirmDialog.ts
│   │   ├── Modal.ts
│   │   ├── Toast.ts
│   │   ├── RichTextEditor.ts
│   │   ├── SelectField.ts
│   │   └── FileUpload.ts
│   ├── fixtures/
│   │   └── test.ts           # extended test with page objects + data tracking
│   ├── data/
│   │   ├── builders.ts       # unique QA Test data
│   │   ├── reference.ts      # stable reference data (documented)
│   │   └── files/            # small sample upload files (svg, csv)
│   └── utils/
│       ├── env.ts            # typed, validated env access
│       └── helpers.ts
├── tests/
│   ├── auth.setup.ts
│   └── <module>/
│       └── <feature>.spec.ts
└── .github/workflows/playwright.yml   # optional CI
```

## Coding standards

- TypeScript strict mode; no `any` without a comment explaining why.
- Use `async`/`await` everywhere, and `await` every Playwright call.
- No `page.waitForTimeout`. Wait on locators, `expect.poll`, or `page.waitForResponse`.
- No `force: true` unless a comment explains the overlay it works around.
- Assertions live in tests, not in page objects. The exception is `expectLoaded()`.
- One test checks one behaviour. Use `test.step` for readable reports.
- Test titles follow the format `<TC-ID> <behaviour> <@tags>`.
- Tests don't depend on each other's order (`fullyParallel: true`). Any shared state goes through
  fixtures.
- Delete created data in fixture teardown, even when the test fails.
- No secrets in code, logs or reports.

## Templates

### src/utils/env.ts
```ts
import 'dotenv/config';

function required(name: string): string {
  const v = process.env[name];
  if (!v) throw new Error(`Missing environment variable ${name}. Copy .env.example to .env and fill it in.`);
  return v;
}

export const env = {
  baseUrl: required('BASE_URL'),
  adminEmail: () => required('ADMIN_EMAIL'),
  adminPassword: () => required('ADMIN_PASSWORD'),
};
```

### playwright.config.ts
```ts
import { defineConfig, devices } from '@playwright/test';
import { env } from './src/utils/env';

export default defineConfig({
  testDir: './tests',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  workers: process.env.CI ? 2 : undefined,
  reporter: [
    ['list'],
    ['html', { open: 'never' }],
    ['json', { outputFile: 'test-results/results.json' }],   // feeds the Execution Report
    ['junit', { outputFile: 'test-results/junit.xml' }],
  ],
  use: {
    baseURL: env.baseUrl,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    viewport: { width: 1366, height: 900 },
  },
  projects: [
    { name: 'setup', testMatch: /.*\.setup\.ts/ },
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'], storageState: '.auth/admin.json' },
      dependencies: ['setup'],
    },
  ],
});
```

### tests/auth.setup.ts
```ts
import { test as setup } from '@playwright/test';
import { LoginPage } from '../src/pages/LoginPage';
import { env } from '../src/utils/env';

setup('authenticate as admin', async ({ page }) => {
  const login = new LoginPage(page);
  await login.goto();
  await login.login(env.adminEmail(), env.adminPassword());
  await page.waitForURL('**/dashboard');
  await page.context().storageState({ path: '.auth/admin.json' });
});
```

### src/pages/BasePage.ts
```ts
import { expect, type Locator, type Page } from '@playwright/test';
import { Sidebar } from '../components/Sidebar';
import { Toast } from '../components/Toast';
import { ConfirmDialog } from '../components/ConfirmDialog';

export abstract class BasePage {
  readonly sidebar: Sidebar;
  readonly toast: Toast;
  readonly confirm: ConfirmDialog;
  protected abstract readonly path: string;
  protected abstract readonly heading: Locator;

  constructor(readonly page: Page) {
    this.sidebar = new Sidebar(page);
    this.toast = new Toast(page);
    this.confirm = new ConfirmDialog(page);
  }

  async goto(): Promise<void> {
    await this.page.goto(this.path);
    await this.expectLoaded();
  }

  async expectLoaded(): Promise<void> {
    await expect(this.heading).toBeVisible();
  }
}
```

### src/pages/LoginPage.ts
```ts
import type { Locator, Page } from '@playwright/test';

export class LoginPage {
  readonly email: Locator;
  readonly password: Locator;
  readonly submit: Locator;

  constructor(readonly page: Page) {
    this.email = page.getByLabel('Email');
    this.password = page.getByLabel('Password');
    this.submit = page.getByRole('button', { name: 'Login' });
  }

  async goto(): Promise<void> {
    await this.page.goto('/login');
  }

  async login(email: string, password: string): Promise<void> {
    await this.email.fill(email);
    await this.password.fill(password);
    await this.submit.click();
  }
}
```

### src/components/DataTable.ts
```ts
import { expect, type Locator, type Page } from '@playwright/test';

export class DataTable {
  readonly root: Locator;
  readonly search: Locator;
  readonly rows: Locator;
  readonly info: Locator;

  constructor(readonly page: Page, scope?: Locator) {
    const base = scope ?? page.locator('.tab-pane.active, body').first();
    this.root = base.locator('table').first();
    this.search = base.getByPlaceholder(/search/i).first();
    this.rows = this.root.locator('tbody tr');
    this.info = base.locator('.dataTables_info, .dt-info').first();
  }

  async searchFor(text: string): Promise<void> {
    await this.search.fill(text);
    await expect(this.info).toBeVisible();
  }

  row(text: string): Locator {
    return this.rows.filter({ hasText: text });
  }

  async columnValues(header: string): Promise<string[]> {
    const headers = await this.root.locator('thead th').allInnerTexts();
    const idx = headers.findIndex(h => h.trim().toLowerCase() === header.toLowerCase());
    if (idx < 0) throw new Error(`Column "${header}" not found in ${headers.join(' | ')}`);
    return this.rows.locator(`td:nth-child(${idx + 1})`).allInnerTexts();
  }

  async sortBy(header: string): Promise<void> {
    await this.root.locator('thead th', { hasText: header }).click();
  }

  async openRowAction(rowText: string, action: string): Promise<void> {
    const row = this.row(rowText);
    await row.locator('.dropdown-toggle, [data-bs-toggle="dropdown"]').click();
    await row.getByRole('link', { name: action }).or(row.getByRole('button', { name: action })).click();
  }
}
```

### src/components/ConfirmDialog.ts (SweetAlert2)
```ts
import { expect, type Locator, type Page } from '@playwright/test';

export class ConfirmDialog {
  readonly root: Locator;
  readonly confirmButton: Locator;
  readonly cancelButton: Locator;

  constructor(readonly page: Page) {
    this.root = page.locator('.swal2-popup');
    this.confirmButton = this.root.locator('.swal2-confirm');
    this.cancelButton = this.root.locator('.swal2-cancel');
  }

  async accept(): Promise<string> {
    await expect(this.root).toBeVisible();
    const text = await this.root.innerText();
    await this.confirmButton.click();
    return text;
  }

  async dismiss(): Promise<void> {
    await this.cancelButton.click();
  }
}
```

### src/components/RichTextEditor.ts (TinyMCE)
```ts
import type { Page } from '@playwright/test';

export class RichTextEditor {
  constructor(readonly page: Page, readonly editorId: string) {}

  async setContent(html: string): Promise<void> {
    await this.page.waitForFunction(id => !!(window as any).tinymce?.get(id), this.editorId);
    await this.page.evaluate(([id, value]) => {
      const ed = (window as any).tinymce.get(id);
      ed.setContent(value);
      (window as any).tinymce.triggerSave(); // without this the form posts an empty field
    }, [this.editorId, html] as const);
  }
}
```

### Example page object: src/pages/categories/CategoriesPage.ts
```ts
import type { Locator, Page } from '@playwright/test';
import { BasePage } from '../BasePage';
import { DataTable } from '../../components/DataTable';

export class CategoriesPage extends BasePage {
  protected readonly path = '/categories';
  protected readonly heading: Locator;
  readonly newCategory: Locator;
  readonly categoriesTab: Locator;
  readonly tagsTab: Locator;
  readonly table: DataTable;

  constructor(page: Page) {
    super(page);
    this.heading = page.getByText('Content Categories & Tags');
    this.newCategory = page.getByRole('button', { name: /new category/i }).or(page.getByRole('link', { name: /new category/i }));
    this.categoriesTab = page.getByRole('tab', { name: 'Categories' }).or(page.getByRole('button', { name: 'Categories', exact: true }));
    this.tagsTab = page.getByRole('tab', { name: 'Tags' }).or(page.getByRole('button', { name: 'Tags', exact: true }));
    this.table = new DataTable(page);
  }
}
```

### src/data/builders.ts
```ts
const stamp = () => `${Date.now().toString(36)}${Math.floor(Math.random() * 1e3)}`;

export const build = {
  category: (over: Partial<{ name: string; description: string }> = {}) => ({
    name: `QA Test Category ${stamp()}`,
    description: 'Created by automation – safe to delete',
    ...over,
  }),
};
```

### src/fixtures/test.ts
```ts
import { test as base, expect } from '@playwright/test';
import { CategoriesPage } from '../pages/categories/CategoriesPage';

type Cleanup = () => Promise<void>;

type Fixtures = {
  categoriesPage: CategoriesPage;
  cleanup: { add: (fn: Cleanup) => void };
};

export const test = base.extend<Fixtures>({
  categoriesPage: async ({ page }, use) => { await use(new CategoriesPage(page)); },
  cleanup: async ({}, use) => {
    const tasks: Cleanup[] = [];
    await use({ add: fn => tasks.push(fn) });
    for (const fn of tasks.reverse()) {
      try { await fn(); } catch (e) { console.warn('cleanup failed', e); }
    }
  },
});

export { expect };
```

### Example spec: tests/categories/search.spec.ts
```ts
import { test, expect } from '../../src/fixtures/test';

test.describe('Categories – search', () => {
  test.beforeEach(async ({ categoriesPage }) => { await categoriesPage.goto(); });

  test('CAT-03 search categories by partial name, any case @regression', async ({ categoriesPage }) => {
    await categoriesPage.table.searchFor('patri');
    await expect(categoriesPage.table.rows).toHaveCount(1);
    await expect(categoriesPage.table.rows.first()).toContainText('Patriarchs');
  });

  test('CAT-06 sort categories by name reorders rows @regression @known-issue', async ({ categoriesPage }) => {
    test.fail(true, 'KI-2: sorting does not reorder rows (DEF-03)');
    await categoriesPage.table.sortBy('Categories Name');
    const names = await categoriesPage.table.columnValues('Categories Name');
    expect(names).toEqual([...names].sort((a, b) => a.localeCompare(b)));
  });
});
```

### package.json (scripts and dev dependencies)
```json
{
  "name": "<app>-e2e",
  "private": true,
  "scripts": {
    "test": "playwright test",
    "test:smoke": "playwright test --grep @smoke",
    "test:regression": "playwright test --grep @regression --grep-invert @known-issue",
    "test:headed": "playwright test --project=chromium --headed --workers=1 --reporter=line",
    "test:ui": "playwright test --ui",
    "report": "playwright show-report",
    "lint": "eslint .",
    "typecheck": "tsc --noEmit"
  },
  "devDependencies": {
    "@playwright/test": "^1.48.0",
    "@types/node": "^20.0.0",
    "dotenv": "^16.4.0",
    "eslint": "^9.0.0",
    "eslint-plugin-playwright": "^2.0.0",
    "typescript": "^5.5.0",
    "typescript-eslint": "^8.0.0",
    "prettier": "^3.3.0"
  }
}
```

### tsconfig.json
```json
{
  "compilerOptions": {
    "target": "ES2022", "module": "ESNext", "moduleResolution": "Bundler",
    "strict": true, "esModuleInterop": true, "skipLibCheck": true,
    "resolveJsonModule": true, "noUnusedLocals": true, "types": ["node"]
  },
  "include": ["src", "tests", "playwright.config.ts"]
}
```

### eslint.config.mjs
```js
import tseslint from 'typescript-eslint';
import playwright from 'eslint-plugin-playwright';

export default tseslint.config(
  { ignores: ['node_modules', 'playwright-report', 'test-results', '.auth'] },
  ...tseslint.configs.recommended,
  { ...playwright.configs['flat/recommended'], files: ['tests/**'] },
  { rules: { 'playwright/no-wait-for-timeout': 'error', 'playwright/no-force-option': 'warn' } },
);
```

### .env.example
```
BASE_URL=https://staging.example.com
ADMIN_EMAIL=
ADMIN_PASSWORD=
```

Adapt the locators to the real application. Inspect each screen and prefer accessible roles and
labels. Where the app lacks good hooks, list the elements that need `data-testid` attributes in
`AUTOMATION_PLAN.md` as a recommendation for the developers.
