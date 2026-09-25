# zlato2re Working Boundaries

These rules apply to every research and implementation session in this project.

- The only writable project is `G:/ws/zlato2re`.
- All created, modified, deleted, moved, and generated files must remain inside `G:/ws/zlato2re`.
- External executables, DLLs, native games, launchers, resources, saves, and fixture files are read-only inputs.
- Redirect external runtime logs, traces, dumps, screenshots, and other outputs into `G:/ws/zlato2re`.
- Do not modify or generate files in `G:/ws/zlato2`, any other project, or any external path.
- Before every state-changing action, verify that the destination is inside `G:/ws/zlato2re`.
- Before launching an external executable or launcher, prevent external autosaves, configs, caches, and logs where possible. If it must write outside `G:/ws/zlato2re`, stop and report before launching.
- Use the existing `zlato2re` structure, configuration, and technology stack; inspect the repository before choosing tools or languages.

- `zlato2` and every other project are immutable and must never be changed.
- External executables, DLLs, resources, saves, and fixture files may only be read or launched; do not edit, overwrite, move, or delete them.
- All logs, traces, dumps, screenshots, and other runtime outputs must be written only inside `G:/ws/zlato2re`.
- Do not permit external autosaves, configuration files, caches, or logs. Configure launched programs to keep them inside `zlato2re` when possible.
- If an external launch would inevitably modify files outside `G:/ws/zlato2re`, stop before launching and report the blocker.
- If implementing the game or any part of it, implement it inside `zlato2re` using this project's existing structure and technology stack.
- Do not impose or assume a language, framework, or other technology before inspecting the project.
- Never transfer implementation, evidence, or research results into `zlato2` or any other project.
