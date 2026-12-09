# Dalembert Operational Playbook

## Verified Operational Commands

### 1. Test Suite & Verification
Run unit and integration test specs within the Bundler environment:
```bash
bundle exec rspec
```

### 2. Local CLI & Server Runner
- CLI:
  ```bash
  bin/dalembert --help
  ```
- Server:
  ```bash
  bin/dalembert-server
  ```

### 3. Release & Deployment Recipe
- Target: `origin/main` (`catclever/Dalembert`)
- Command:
  ```bash
  git add <files>
  git commit -m "<type>: <description>"
  git push origin main
  ```
