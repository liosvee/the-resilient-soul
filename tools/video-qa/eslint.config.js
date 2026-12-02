// Lint for the QA engine: `npm run lint`. Type-aware so it catches unhandled promises
// and unsafe `any` flows, not just style.
import js from "@eslint/js";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["node_modules/**"] },
  js.configs.recommended,
  ...tseslint.configs.recommendedTypeChecked,
  {
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
    rules: {
      // node:test runs test()/describe() itself; awaiting them is not the convention
      "@typescript-eslint/no-floating-promises": ["error", {
        allowForKnownSafeCalls: [{ from: "package", package: "node:test", name: ["test", "describe", "it", "suite"] }],
      }],
    },
  },
  {
    files: ["src/__tests__/**/*.ts"],
    // test doubles implement async interfaces with synchronous bodies
    rules: { "@typescript-eslint/require-await": "off" },
  },
  { files: ["eslint.config.js"], ...tseslint.configs.disableTypeChecked },
);
