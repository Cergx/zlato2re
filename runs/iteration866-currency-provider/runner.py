from __future__ import annotations
import ctypes as C, ctypes.wintypes as W
import datetime as dt, hashlib, json, os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from automation.disposable import WORK, reset
from automation.goldenctl import process_rows, _modules
from automation.host_paths import resolve_host_path, project_relative
from automation.lifecycle import norm, parent_map, terminate_owned
from automation.render_capture import _is_child
sys.path.insert(0, str(ROOT / "runs/kotar-type12-phrase31ca-iter548"))
import probe_type12 as probe

SERVER_SHA = "418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837"
SERVER_BASE = 0x14000000
GLOBALS = {"metadata_provider": 0x14088DFC, "quest_item_key_provider": 0x14088E0C}
TARGET_KEYS = (b"MON_1_0_1", b"MONEY", b"QST_1_0_51")
RESULT = {"schema":"zlato2re.native-provider-snapshot.v1", "run":project_relative(RUN),
          "intent":"Iteration866 bounded read-only startup snapshot, complete native map retention and currency/QST positive-control searches in the two installer-wired maps; no foreground acquisition, screenshot, input, debugger, INT3, or process-memory writes.",
          "source_server_sha256":None,"status":"FAILED","process":None,"modules":[],
          "interfaces":{},"protected_input_integrity":{},"cleanup":{},"errors":[]}


def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def digest(b): return hashlib.sha256(b).hexdigest()
def save(): (RUN / "snapshot.json").write_text(json.dumps(RESULT,indent=2)+"\n",encoding="utf-8")
def readmem(handle,address,size):
    buf=C.create_string_buffer(size); got=C.c_size_t()
    if not probe.k.ReadProcessMemory(handle,C.c_void_p(address),buf,size,C.byref(got)) or got.value != size:
        raise C.WinError(C.get_last_error())
    return bytes(buf.raw)
def read32(handle,address): return int.from_bytes(readmem(handle,address,4),"little")
def read_cstr(handle,address,limit=256):
    out=bytearray()
    while len(out)<limit:
        remaining=limit-len(out)
        block=None
        for size in (min(64,remaining),min(32,remaining),min(16,remaining),min(8,remaining),min(4,remaining),1):
            try:
                block=readmem(handle,address+len(out),size)
                break
            except OSError:
                continue
        if block is None:
            raise RuntimeError(f"unreadable key string at {hex(address+len(out))}")
        end=block.find(b"\0")
        if end>=0: return bytes(out)+block[:end]
        out.extend(block)
    raise RuntimeError(f"unterminated key string at {hex(address)}")
def search_map(handle,obj):
    capacity=read32(handle,obj+4)
    buckets=read32(handle,obj+0xc)
    declared=read32(handle,obj+0x18)
    if not 0<capacity<=4096 or not buckets or not 0<declared<=10000:
        raise RuntimeError(f"map bounds rejected at {hex(obj)}: capacity={capacity}, buckets={hex(buckets)}, entries={declared}")
    visited=set();matches=[];cycles=[];records=[];max_hops=declared+1
    for bucket in range(capacity):
        node=read32(handle,buckets+bucket*4);hops=0
        while node:
            if node in visited:
                cycles.append({"bucket":bucket,"node":hex(node)})
                break
            if hops>=max_hops:
                cycles.append({"bucket":bucket,"node":hex(node),"reason":"chain limit"})
                break
            visited.add(node);hops+=1
            entry=readmem(handle,node,12)
            key_ptr=int.from_bytes(entry[:4],"little")
            value=int.from_bytes(entry[4:8],"little")
            if not key_ptr:
                raise RuntimeError(f"null key pointer in resolver map node {hex(node)}")
            next_node=int.from_bytes(entry[8:12],"little")
            key=read_cstr(handle,key_ptr)
            records.append({"key_hex":key.hex(),"value":value,"node_raw_hex":entry.hex()})
            if key in TARGET_KEYS:
                matches.append({"bucket":bucket,"node":hex(node),"key_ptr":hex(key_ptr),"key":key.decode("ascii"),"value":value,"value_hex":hex(value),"next":hex(next_node)})
            node=next_node
    return {"object":hex(obj),"bucket_count":capacity,"bucket_array":hex(buckets),"declared_entry_count":declared,"visited_entry_count":len(visited),"complete_table_walk":len(visited)==declared and not cycles,"cycles_or_bound_violations":cycles,"exact_keys":[key.decode("ascii") for key in TARGET_KEYS],"matches":matches,"records":records}

def main():
    cfg={k:resolve_host_path(k,must_exist=True) for k in ("authoritative_zlato2","authoritative_dxwnd","legacy_zlato2")}
    source=cfg["authoritative_zlato2"] / "Server.dll"
    source_bytes=source.read_bytes(); RESULT["source_server_sha256"]=digest(source_bytes)
    if RESULT["source_server_sha256"] != SERVER_SHA: raise RuntimeError("authoritative Server.dll identity changed")
    input_before={k:probe.tree_fingerprint(v) for k,v in cfg.items()}
    RESULT["protected_input_before"]=input_before
    existing=probe.runtime_processes()
    if existing: raise RuntimeError(f"preexisting disposable processes: {existing}")
    reset(); RESULT["prelaunch_disposable_reset"]=True
    reg=probe._reg_snapshot()
    before={}
    for base in (WORK/"game",WORK/"dxwnd"):
        for p in base.rglob("*"):
            if p.is_file():
                st=p.stat(); before[str(p.resolve()).casefold()]=(st.st_size,st.st_mtime_ns)
    env=os.environ.copy()
    for name in ("TEMP","TMP","LOCALAPPDATA","APPDATA"):
        p=RUN/"local"/name.casefold();p.mkdir(parents=True,exist_ok=True);env[name]=str(p)
    dx=WORK/"dxwnd"/"dxwnd.exe"; game=WORK/"game"/"GoldenLand.exe"
    launcher=None; pid=None; handle=None
    try:
        launcher=subprocess.Popen([str(dx),"/C:dxwnd.ini","/R:1"],cwd=dx.parent,env=env,
                                  stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        RESULT["launcher_pid"]=launcher.pid
        deadline=time.monotonic()+90
        while time.monotonic()<deadline:
            parents=parent_map(probe._api())
            candidates=[r for r in process_rows() if r.get("name","").casefold()=="goldenland.exe"
                        and r.get("executable_path") and norm(r["executable_path"])==norm(str(game))
                        and _is_child(int(r["pid"]),launcher.pid,parents)]
            if len(candidates)>1: raise RuntimeError(f"ambiguous owned GoldenLand children: {candidates}")
            if candidates: break
            time.sleep(.25)
        else: raise RuntimeError("no disposable GoldenLand child within90s")
        pid=int(candidates[0]["pid"]); RESULT["process"]={"pid":pid,"executable_path":candidates[0]["executable_path"],"parent_pid":candidates[0].get("parent_pid"),"ownership":"exact work/game image and child of this run's DXWnd PID"}
        module_deadline=time.monotonic()+40
        server_module=None
        while time.monotonic()<module_deadline:
            modules=_modules(probe._api(),pid)
            server_module=next((m for m in modules if m["name"].casefold()=="server.dll"),None)
            if server_module: break
            time.sleep(.25)
        RESULT["modules"]=modules
        if not server_module: raise RuntimeError("Server.dll not yet loaded; startup pointer snapshot unavailable")
        server_path=Path(server_module["path"])
        server_hash=digest(server_path.read_bytes())
        if norm(server_path)!=norm(str(WORK/"game"/"Server.dll")) or server_hash!=SERVER_SHA:
            raise RuntimeError(f"loaded Server.dll path/hash mismatch: {server_path} {server_hash}")
        base=int(server_module["base"],16)
        RESULT["server_identity"]={"path":str(server_path),"sha256":server_hash,"base":hex(base),"image_size":server_module["image_size"],"preferred_base":hex(SERVER_BASE)}
        handle=probe.k.OpenProcess(0x0010|0x0400,False,pid)
        if not handle: raise C.WinError(C.get_last_error())
        # No foreground operation is required or attempted; no screenshot or input is sent.
        for key,preferred_va in GLOBALS.items():
            global_address=base+(preferred_va-SERVER_BASE)
            obj=read32(handle,global_address)
            entry={"global_preferred_va":hex(preferred_va),"global_live_va":hex(global_address),"object":hex(obj)}
            if obj:
                header=readmem(handle,obj,0x40)
                entry["object_header"]={"address":hex(obj),"length":len(header),"raw_hex":header.hex(),"dwords_le":[hex(int.from_bytes(header[i:i+4],"little")) for i in range(0,len(header),4)]}
                vtable=read32(handle,obj);slot=read32(handle,vtable+0x2c)
                entry.update({"vtable":hex(vtable),"vtable_plus_2c":hex(slot)})
                owner=next((m for m in modules if int(m["base"],16)<=slot<int(m["base"],16)+m["image_size"]),None)
                if owner:
                    entry["target_module"]={"name":owner["name"],"base":owner["base"],"path":owner["path"],"file_sha256":next((m.get("file_sha256") for m in modules if m["name"].casefold()==owner["name"].casefold() and m.get("path")==owner["path"]),None)}
                    if owner["name"].casefold()=="goldenland.exe":
                        module_base=int(owner["base"],16)
                        module_end=module_base+int(owner["image_size"])
                        if not module_base<=slot<module_end or norm(owner["path"])!=norm(str(WORK/"game"/"GoldenLand.exe")):
                            raise RuntimeError(f"resolver target is not inside the verified disposable executable: {owner}")
                        code=readmem(handle,slot,min(256,module_end-slot))
                        entry["runtime_code_capture"]={"address":hex(slot),"length":len(code),"raw_hex":code.hex(),"sha256":digest(code),"mapping":"LIVE MEMORY ONLY. The packed GoldenLand.exe file is not treated as a valid VA mapping."}
                    elif owner["name"].casefold()=="server.dll":
                        delta=slot-int(owner["base"],16)
                        static_va=SERVER_BASE+delta
                        static_offset,expected=probe.read_pe_va(source,static_va,SERVER_BASE)
                        live=readmem(handle,slot,len(expected))
                        entry["target_byte_check"]={"static_va":hex(static_va),"file_offset":hex(static_offset),"expected":expected.hex(),"live":live.hex(),"match":live==expected}
                else: entry["target_module"]="outside enumerated module ranges"
            RESULT["interfaces"][key]=entry
        RESULT["target_key_search"]={}
        for key in GLOBALS:
            obj=int(RESULT["interfaces"][key]["object"],16)
            if obj: RESULT["target_key_search"][key]=search_map(handle,obj)
        helper_address=0x4031C4
        helper_owner=next((m for m in modules if int(m["base"],16)<=helper_address<int(m["base"],16)+m["image_size"]),None)
        if helper_owner is None or helper_owner["name"].casefold()!="goldenland.exe" or norm(helper_owner["path"])!=norm(str(WORK/"game"/"GoldenLand.exe")):
            raise RuntimeError(f"key-lookup helper is not in the validated disposable GoldenLand image: {helper_owner}")
        helper_code=readmem(handle,helper_address,min(256,int(helper_owner["image_size"])-(helper_address-int(helper_owner["base"],16))))
        RESULT["helper_runtime_code_capture"]={"address":hex(helper_address),"length":len(helper_code),"raw_hex":helper_code.hex(),"sha256":digest(helper_code),"module":helper_owner["name"],"module_file_sha256":next((m.get("file_sha256") for m in modules if m["name"].casefold()=="goldenland.exe" and m.get("path")==helper_owner["path"]),None),"mapping":"LIVE MEMORY ONLY. The packed GoldenLand.exe file is not treated as a valid VA mapping."}
        hash_address=0x403044
        hash_owner=next((m for m in modules if int(m["base"],16)<=hash_address<int(m["base"],16)+m["image_size"]),None)
        if hash_owner is None or hash_owner["name"].casefold()!="goldenland.exe" or norm(hash_owner["path"])!=norm(str(WORK/"game"/"GoldenLand.exe")):
            raise RuntimeError(f"key hash helper is not in the validated disposable GoldenLand image: {hash_owner}")
        hash_code=readmem(handle,hash_address,min(256,int(hash_owner["image_size"])-(hash_address-int(hash_owner["base"],16))))
        RESULT["hash_runtime_code_capture"]={"address":hex(hash_address),"length":len(hash_code),"raw_hex":hash_code.hex(),"sha256":digest(hash_code),"module":hash_owner["name"],"module_file_sha256":next((m.get("file_sha256") for m in modules if m["name"].casefold()=="goldenland.exe" and m.get("path")==hash_owner["path"]),None),"mapping":"LIVE MEMORY ONLY. The packed GoldenLand.exe file is not treated as a valid VA mapping."}
        RESULT["status"]="OBSERVED_READ_ONLY_STARTUP_POINTERS_AND_TARGET_KEY_SEARCH"
    except Exception as e:
        RESULT["error"]=f"{type(e).__name__}: {e}"
        RESULT["errors"].append(RESULT["error"])
    finally:
        if handle:
            probe.k.CloseHandle(handle)
        if pid:
            try:
                rows=[r for r in process_rows() if int(r["pid"])==pid]
                if rows:
                    if norm(rows[0].get("executable_path") or "")!=norm(str(WORK/"game"/"GoldenLand.exe")):
                        raise RuntimeError(f"refusing to terminate changed game image: {rows[0]}")
                    terminate_owned(pid,str(WORK/"game"/"GoldenLand.exe"))
            except Exception as e: RESULT["errors"].append(f"game cleanup: {e}")
        if launcher:
            try:
                rows=[r for r in process_rows() if int(r["pid"])==launcher.pid]
                if rows:
                    if norm(rows[0].get("executable_path") or "")!=norm(str(WORK/"dxwnd"/"dxwnd.exe")):
                        raise RuntimeError(f"refusing to terminate changed DXWnd image: {rows[0]}")
                    terminate_owned(launcher.pid,str(WORK/"dxwnd"/"dxwnd.exe"))
                launcher.wait(timeout=10)
            except Exception as e: RESULT["errors"].append(f"DXWnd cleanup: {e}")
        try: RESULT["registry_restore_errors"]=probe._restore_registry(reg)
        except Exception as e: RESULT["errors"].append(f"HKCU restore: {e}")
        try:
            changed=[]
            for basepath in (WORK/"game",WORK/"dxwnd"):
                for p in basepath.rglob("*"):
                    if p.is_file():
                        st=p.stat();prior=before.get(str(p.resolve()).casefold())
                        if prior!=(st.st_size,st.st_mtime_ns):
                            out=RUN/"work-delta"/p.relative_to(WORK);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(p.read_bytes())
                            changed.append({"relative":p.relative_to(WORK).as_posix(),"sha256":digest(p.read_bytes()),"preserved_copy":project_relative(out)})
            RESULT["work_changes_before_reset"]=changed
        except Exception as e: RESULT["errors"].append(f"work delta: {e}")
        try: reset();RESULT["cleanup"]["disposable_reset"]=True
        except Exception as e: RESULT["cleanup"]["disposable_reset"]=False;RESULT["errors"].append(f"reset: {e}")
        try:
            remaining=probe.runtime_processes();RESULT["cleanup"]["remaining_owned_processes"]=remaining;RESULT["cleanup"]["no_owned_orphans"]=not remaining
        except Exception as e: RESULT["errors"].append(f"orphan inventory: {e}")
        try:
            after={k:probe.tree_fingerprint(v) for k,v in cfg.items()};RESULT["protected_input_after"]=after
            RESULT["protected_input_integrity"]={k:input_before[k]["manifest_sha256"]==after[k]["manifest_sha256"] for k in cfg}
        except Exception as e: RESULT["errors"].append(f"protected input check: {e}")
        if RESULT.get("errors") or not RESULT.get("cleanup",{}).get("no_owned_orphans",False) or not all(RESULT.get("protected_input_integrity",{}).values()): RESULT["status"]="FAILED_CLEANUP_OR_INTEGRITY"
        RESULT["completed_utc"]=utc();save()
    return 0 if RESULT["status"]=="OBSERVED_READ_ONLY_STARTUP_POINTERS_AND_TARGET_KEY_SEARCH" else 2

if __name__=="__main__": raise SystemExit(main())
