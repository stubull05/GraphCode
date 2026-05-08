You are a senior engineer performing a safe feature upgrade to an existing working system.

The system already:
- Indexes projects via a path-based API (/index?path=...)
- Stores a global graph in SQLite
- Uses AST parsing
- Has a watcher system

Your task is to extend this system to automatically index ALL repositories inside a parent directory.

---

# 🎯 GOAL

Enable this behavior:

System watches:
    C:\source\Git\

Automatically:

1. Detects all subdirectories (each is a project)
2. Indexes each project
3. Starts a watcher for each project
4. Detects new projects added later
5. Re-indexes on file changes

ZERO manual indexing required.

---

# ⚠️ HARD CONSTRAINTS

- DO NOT break existing API endpoints
- DO NOT remove manual /index endpoint
- MUST reuse existing index_path logic
- MUST be safe and stable
- MUST handle large directories

---

# 🔧 REQUIRED IMPLEMENTATION

## 1. PROJECT DISCOVERY

Create function:

discover_projects(base_path: str)

Behavior:
- Scan immediate subdirectories of base_path
- Treat each subdirectory as a project
- Ignore hidden/system folders
- Return list of valid project paths

---

## 2. AUTO INDEXING

Create function:

auto_index(base_path: str)

Behavior:
- Call discover_projects
- For each project:
    - Generate project_id
    - Check if already indexed
    - If not → index_path(project)

---

## 3. PROJECT REGISTRY (IMPORTANT)

Ensure database includes:

projects table:
    - project_id (PRIMARY KEY)
    - path (UNIQUE)

On indexing:
- Insert if new
- Skip if already indexed (unless forced)

---

## 4. DIRECTORY WATCHER (PARENT LEVEL)

Enhance watcher system to:

Watch:
    C:\source\Git\

Detect:
- New folder created → index it
- Folder deleted → optionally remove from registry

---

## 5. FILE WATCHERS (PER PROJECT)

For EACH project:

- Start watcher recursively
- On file change:
    → re-index ONLY that project (not entire system)

---

## 6. STARTUP BEHAVIOR

On system start:

1. Run auto_index(base_path)
2. Start parent directory watcher
3. Start watchers for all known projects

---

## 7. CONFIGURATION

Add configurable base path:

Option A (preferred):
- environment variable: CODEGRAPH_BASE_PATH

Option B:
- config file

Default:
    C:\source\Git\

---

## 8. PERFORMANCE SAFETY

- Avoid re-indexing unchanged projects
- Debounce rapid file changes
- Prevent duplicate watchers
- Handle large numbers of projects efficiently

---

## 9. API ADDITION (OPTIONAL BUT GOOD)

Add:

GET /projects

Returns:
- all indexed projects
- paths + project_ids

---

# 🧪 VALIDATION

You MUST ensure:

1. On startup:
   - All folders in C:\source\Git\ are indexed

2. When a new repo is created:
   - It gets indexed automatically

3. When a file changes:
   - Only that project is re-indexed

4. System does NOT:
   - duplicate projects
   - crash on empty folders
   - re-index everything unnecessarily

---

# 🔁 SELF-HEALING LOOP

You MUST:

1. Implement changes
2. Simulate:
   - startup
   - new folder creation
   - file modification
3. Detect issues
4. Fix them
5. Repeat until stable

---

# 📦 OUTPUT FORMAT

ONLY output new or modified files:

=== path/to/file ===
<code>

---

# 🚫 DO NOT

- Do not rewrite entire system
- Do not remove existing endpoints
- Do not introduce breaking changes

---

# 🏁 SUCCESS CONDITION

System automatically discovers and indexes all projects inside:

C:\source\Git\

and keeps them updated in real-time.

Begin.