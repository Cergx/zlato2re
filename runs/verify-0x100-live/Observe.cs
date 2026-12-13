using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Threading;
using System.Web.Script.Serialization;

static class Observe
{
    const uint Call=0x1401bd41, Ret=0x1401bd46, Draw=0x140568f3, DrawRet=0x140568f8,
        Seed=0x1406c0a4, RawRet=0x14006200, AttackGate=0x14056939, Scalar=0x14056958,
        Factor=0x140569f8, Config=0x14056a24, TargetFlag=0x14056a35, Round=0x14056a4c,
        Add=0x14056dbf, Store=0x14056e07, TlsIndex=0x1407cd00,
        FactorCall=0x140569f3, F1=0x1400a894, F2=0x1400a89e, F3=0x1400a8c2, F4=0x1400a8cc,
        F5=0x1400a8d6, F6=0x1400a8ec, F7=0x1400a904, F8=0x1400a936, F9=0x1400a95e,
        F10=0x1400a982, F11=0x1400a9ae, F12=0x1400a9dc, F13=0x1400a9ee, F14=0x1400a9f3,
        BranchQ=0x14056103, BranchE=0x14056096, BranchAlt=0x140569c9,
        PArg=0x1405608c, PTest=0x14056094, EbpSample=0x1400be70, Mod32Ret=0x1400c00e, Mod34Ret=0x1400bc6b,
        Hv20=0x1400a54a, Hv1c=0x1400a554, Hv24=0x1400a55e,
        RgHandle=0x1400c5ac, RgF=0x1400c5b7, RgRow=0x1400c5fb, RgV=0x1400c60d,
        RgG=0x1400c632, RgModLo=0x1400c684, RgModHi=0x1400c6d1, RngRet=0x140568df,
        CritPct=0x14056923, RollDraw=0x14006269, CritVal=0x1405696a, HitCfg=0x1405697b,
        DefPct=0x1405698b, DefVerdict=0x140569a0, DefEntry=0x140569a9, Early10=0x14056e27,
        Sk6=0x1400a51c, St5a8=0x1400a526, Row1=0x1400a574, Coef1=0x1400a582,
        Row2=0x1400a5c4, Coef2=0x1400a5d2, Row3=0x1400a616, Coef3=0x1400a628,
        Mod13=0x1400a688, Factor100=0x140569ce,
        DistA=0x1401ce82, DistC=0x1401cea1, PostApply=0x1401cf0d;
    static uint ctx;
    static uint TargetKey;   // 0 = wildcard: accept any valid target != source
    static uint SourceKey = 22; // expected event source actor key
    static uint WatchKey = 2;   // READY target row when TargetKey is wildcard
    static uint MaskFilter;      // 0 = any mask; else (input[2]&0x1c0) must match to select
    static bool qSeen;           // BRANCH_Q fired in the selected invocation
    static uint CapturedKey; // actual target key bound at CALL_CALC/FACTOR_CALL
    static bool IsTarget(uint k) { return k!=0 && k!=SourceKey && (TargetKey==0 || k==TargetKey); }
    static uint Tgt(string which) { return (which=="full7"||which=="empty7"||which=="badctx") ? 7u : ((which=="full31"||which=="empty31"||which=="badctx31") ? 1u : 2u); }
    static uint Src(string which) { return (which=="full31"||which=="empty31"||which=="badctx31") ? 3u : 22u; }
    static uint CtxKey(string which) { return which=="badctx" ? 9u : (which=="badctx31" ? 8u : Tgt(which)); }
    const uint Go=0x10002, Pass=0x80010001, DebugOnly=0x10010, ReadAll=0x10037;
    const uint GetSet=0x18, SuspendResume=2;

    [StructLayout(LayoutKind.Sequential)]
    struct Context
    {
        public uint Flags, D0,D1,D2,D3,D6,D7;
        [MarshalAs(UnmanagedType.ByValArray,SizeConst=112)] public byte[] FloatSave;
        public uint Gs, Fs, Es, Ds, Edi, Esi, Ebx, Edx, Ecx, Eax, Ebp, Eip, Cs, Eflags, Esp, Ss;
        [MarshalAs(UnmanagedType.ByValArray,SizeConst=512)] public byte[] Fx;
        public uint[] Slots() { return new []{D0,D1,D2,D3}; }
        public int Cw() { return BitConverter.ToUInt16(Fx,0); }
    }

    // Win32 DEBUG_EVENT union (32-bit process); only the needed fields.
    [StructLayout(LayoutKind.Explicit,Size=96)]
    struct Event
    {
        [FieldOffset(0)] public uint Code;
        [FieldOffset(4)] public uint Pid;
        [FieldOffset(8)] public uint Tid;
        [FieldOffset(12)] public uint ExceptionCode;
        [FieldOffset(24)] public uint ExceptionAddress;
        [FieldOffset(92)] public uint FirstChance;
        [FieldOffset(12)] public IntPtr File;
        [FieldOffset(12)] public IntPtr NewThread;
        [FieldOffset(20)] public IntPtr FirstThread;
        [FieldOffset(16)] public uint ThreadTeb;
        [FieldOffset(36)] public uint FirstTeb;
    }

    [DllImport("kernel32",SetLastError=true)] static extern bool DebugActiveProcess(uint pid);
    [DllImport("kernel32",SetLastError=true)] static extern bool DebugActiveProcessStop(uint pid);
    [DllImport("kernel32",SetLastError=true)] static extern bool DebugSetProcessKillOnExit(bool kill);
    [DllImport("kernel32",SetLastError=true)] static extern bool WaitForDebugEvent(out Event ev, uint ms);
    [DllImport("kernel32",SetLastError=true)] static extern bool ContinueDebugEvent(uint pid,uint tid,uint status);
    [DllImport("kernel32",SetLastError=true)] static extern IntPtr OpenThread(uint access,bool inherit,uint tid);
    [DllImport("kernel32",SetLastError=true)] static extern bool CloseHandle(IntPtr h);
    [DllImport("kernel32",SetLastError=true)] static extern uint SuspendThread(IntPtr h);
    [DllImport("kernel32",SetLastError=true)] static extern uint ResumeThread(IntPtr h);
    [DllImport("kernel32",SetLastError=true)] static extern bool GetThreadContext(IntPtr h,ref Context c);
    [DllImport("kernel32",SetLastError=true)] static extern bool SetThreadContext(IntPtr h,ref Context c);
    [DllImport("kernel32",SetLastError=true)] static extern bool ReadProcessMemory(IntPtr p,IntPtr a,byte[] buf,uint n,out uint got);
    [DllImport("kernel32",SetLastError=true)] static extern bool GetThreadSelectorEntry(IntPtr h,uint selector,out ulong entry);
    [DllImport("kernel32",SetLastError=true)] static extern IntPtr VirtualAlloc(IntPtr address,uint size,uint type,uint protect);
    [DllImport("kernel32",SetLastError=true)] static extern uint TlsAlloc();
    [DllImport("kernel32",SetLastError=true)] static extern bool TlsSetValue(uint index,IntPtr value);
    [DllImport("kernel32",CallingConvention=CallingConvention.Winapi)] static extern uint GetCurrentThreadId();
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] delegate int FixtureCall();

    sealed class ThreadState { public uint Teb; public bool Ignored; public uint Caller,Stack; public uint[] Slots=new uint[4]; }
    static readonly Dictionary<uint,ThreadState> threads=new Dictionary<uint,ThreadState>();
    static readonly JavaScriptSerializer json=new JavaScriptSerializer();
    static readonly Stopwatch clock=new Stopwatch();
    static StreamWriter trace, outcomes;
    static IntPtr process;
    static string folder, mode;
    static bool ready, attached, attachBreak, storeSeen, eventValid, stopRequested;
    static long finished=-1;
    static uint selected, caller, callerStack, frame, input, buffer, source, target, drawStack, tls, index;
    static uint MaxCalls=1, callIndex;
    static bool willDraw, seedSeen, rawSeen;
    static uint lastCfg;
    static int hitCount;
    static bool isBranch, rollSeen;
    static uint rollWindow, rowptrR, rowptr1, rowptr2, rowptr3;
    static uint preTarget, preLife, prePool, preFlag;
    sealed class PostRec { public uint callIdx, target; }
    static readonly Dictionary<uint,PostRec> awaitingPost=new Dictionary<uint,PostRec>();
    const int WatchSlot=1;           // DR slot multiplexed as the mask-write watchpoint while waiting
    const uint WatchDr7Bits=0xD00000; // slot1: RW=01 (write), LEN=11 (dword)
    static uint watchAddr;             // watched mask dword, 0 = disarmed
    static uint watchActor;            // join id for writes: game = actor ptr, synth = actor key
    static uint synthCall, synthRet;   // synth-mode call/return addrs (argv)
    static bool synth;                 // synth harness mode (no game frame/actor checks)
    static bool shortMode;             // short game mode: CALL/RET plus mask watch only, no chain
    static uint Commit=0x14019fc2;         // attack-commit call site (short/synth slot2)
    static uint synthActor;                // synth-mode fake actor block (argv)
    static uint lifeAddr;                // attacker server-LIFE dword sampled at COMMIT, 0 = disabled
    static uint synthTarget;               // synth-mode fake target block (argv)
    static readonly Dictionary<uint,uint> writerLens=new Dictionary<uint,uint>
    {
        {0x14019c12,10},{0x14019d24,6},{0x1401a0ec,6},{0x1401a1f9,10},
        {0x1401d60f,10},{0x1401d625,10},{0x1401d63e,10},{0x1401d6f9,6}
    };
    sealed class WriteRec { public uint writer, writerNext, mask; }
    static readonly Dictionary<uint,WriteRec> lastWrite=new Dictionary<uint,WriteRec>();
    sealed class CommitRec { public uint mask, target, ap, atkLife; public object write; }
    static readonly Dictionary<uint,CommitRec> lastCommit=new Dictionary<uint,CommitRec>();
    static uint commitStepAddr; // pending commit step-over return addr, 0 = none (single AI thread)

    static Dictionary<string,object> Data(params object[] pairs)
    {
        var d=new Dictionary<string,object>();
        for(int i=0;i<pairs.Length;i+=2) d.Add((string)pairs[i],pairs[i+1]);
        return d;
    }
    static void Check(bool good,string message) { if(!good) throw new InvalidOperationException(message); }
    static void Win(bool good,string message) { if(!good) throw new System.ComponentModel.Win32Exception(Marshal.GetLastWin32Error(),message); }
    static IntPtr Ptr(uint p) { return new IntPtr(unchecked((int)p)); }
    static uint Addr(IntPtr p) { return unchecked((uint)p.ToInt32()); }
    static uint At(uint p,int off) { return unchecked(p+(uint)off); }
    static byte[] Read(uint p,int n)
    {
        var b=new byte[n]; uint got;
        bool ok=ReadProcessMemory(process,Ptr(p),b,(uint)n,out got);
        Win(ok && got==n,"ReadProcessMemory @"+p.ToString("x8"));
        return b;
    }
    static uint U(uint p,int off=0) { return BitConverter.ToUInt32(Read(At(p,off),4),0); }
    static int I(uint p,int off=0) { return unchecked((int)U(p,off)); }
    static int[] Words(uint p)
    {
        byte[] b=Read(p,20); var result=new int[5];
        for(int i=0;i<5;i++) result[i]=BitConverter.ToInt32(b,4*i);
        return result;
    }
    static void Line(StreamWriter stream,Dictionary<string,object> data) { stream.WriteLine(json.Serialize(data)); }
    static void Note(string tag,params object[] data)
    {
        var row=Data(data); row.Add("tag",tag); row.Add("ms",clock.ElapsedMilliseconds);
        Line(trace,row);
    }
    static Context Get(IntPtr h,uint flags=ReadAll)
    {
        var c=new Context { Flags=flags, FloatSave=new byte[112], Fx=new byte[512] };
        Win(GetThreadContext(h,ref c),"GetThreadContext");
        return c;
    }
    static void Arm(uint tid,IntPtr h,ThreadState t,uint[] next,string reason)
    {
        var before=Get(h,DebugOnly);
        Check(before.Slots().SequenceEqual(t.Slots),"DR address changed outside schedule");
        uint want=Dr7For(next);
        var c=before;
        c.Flags=DebugOnly; c.D0=next[0]; c.D1=next[1]; c.D2=next[2]; c.D3=next[3]; c.D6=0; c.D7=want;
        Win(SetThreadContext(h,ref c),"SetThreadContext debug registers only");
        var after=Get(h,DebugOnly);
        Check(after.Slots().SequenceEqual(next) && (after.D7 & 0xffff00ff)==want,"DR address/enable/type readback");
        t.Slots=next;
        Note("ARM","tid",tid,"reason",reason,"before",before.Slots(),"dr7_before",before.D7,
            "after",after.Slots(),"dr7_after",after.D7);
    }

    static uint Dr7For(uint[] next)
    {
        uint mask=0;
        for(int i=0;i<4;i++) if(next[i]!=0) mask|=1u<<(2*i);
        if(watchAddr!=0 && next[WatchSlot]==watchAddr) mask|=WatchDr7Bits;
        return mask;
    }
    static uint ResolveWriter(uint trappedEip)
    {
        foreach(var kv in writerLens) if(trappedEip-kv.Value==kv.Key) return kv.Key;
        return 0;
    }
    static uint GameWatch()
    {
        var a=ReadyActors();
        if(a==null) { Note("MASKWATCH_DEFERRED"); return 0; }
        uint addr=At(a[2],0xf54);
        if(addr!=watchAddr) { watchAddr=addr; watchActor=a[2]; lastWrite.Clear(); lastCommit.Clear(); Note("MASKWATCH_BOUND","actor",a[2],"addr",addr); }
        return addr;
    }
    static object MaskSrc(uint id)
    {
        WriteRec rec;
        if(lastWrite.TryGetValue(id,out rec)) return Data("writer",rec.writer,"writer_next",rec.writerNext,"mask",rec.mask);
        return null;
    }
    static object CommitSrc(uint id)
    {
        CommitRec rec;
        if(lastCommit.TryGetValue(id,out rec)) return Data("mask",rec.mask,"target",rec.target,"ap",rec.ap,"atk_life",rec.atkLife,"write",rec.write);
        return null;
    }
    static void Install(uint tid,IntPtr thread,uint teb)
    {
        var t=new ThreadState {Teb=teb}; threads.Add(tid,t);
        var existing=Get(thread,DebugOnly);
        Check((existing.D7&0xff)==0 && existing.Slots().All(x=>x==0),"target thread already has breakpoint state");
        if(selected==0 && finished<0)
        {
            if(synth) Arm(tid,thread,t,new []{synthCall,watchAddr,Commit,0u},"INSTALL");
            else if(shortMode) Arm(tid,thread,t,new []{Call,GameWatch(),Commit,0u},"INSTALL");
            else Arm(tid,thread,t,new []{Call,GameWatch(),0u,0u},"INSTALL");
        }
    }
    static void ClearOtherThreads(uint except,bool stopped)
    {
        foreach(var p in threads)
        {
            if(p.Key==except || p.Value.Slots.All(x=>x==0)) continue;
            IntPtr h=OpenThread(GetSet|SuspendResume,false,p.Key);
            Win(h!=IntPtr.Zero,"OpenThread cleanup "+p.Key);
            try
            {
                if(!stopped) Win(SuspendThread(h)!=uint.MaxValue,"SuspendThread cleanup");
                try { Arm(p.Key,h,p.Value,new uint[4],"CLEAR"); }
                finally { if(!stopped) Win(ResumeThread(h)!=uint.MaxValue,"ResumeThread cleanup"); }
            }
            finally { CloseHandle(h); }
        }
    }
    static uint Teb(uint tid,ThreadState t,IntPtr thread,Context c)
    {
        uint b=t.Teb;
        try { if(b!=0 && U(b,0x18)==b && U(b,0x24)==tid) return b; }
        catch(System.ComponentModel.Win32Exception) { }
        ulong entry;
        Win(GetThreadSelectorEntry(thread,c.Fs,out entry),"GetThreadSelectorEntry FS");
        b=(uint)(((entry>>16)&0xffff)|((entry>>16)&0xff0000)|((entry>>32)&0xff000000));
        Check(b!=0 && U(b,0x18)==b && U(b,0x24)==tid,"FS descriptor is not the selected x86 TEB");
        t.Teb=b;
        return b;
    }
    static uint Slot(uint teb,uint i)
    {
        Check(i<1088,"unbound Server CRT TLS index");
        if(i<64) return U(teb,0xe10+4*(int)i);
        uint expansion=U(teb,0xf94);
        return expansion==0?0:U(expansion,4*(int)(i-64));
    }
    static void Bind(Context c)
    {
        Check(c.Ebp==frame && U(frame)==caller && U(frame,4)==Ret && U(frame,8)==input &&
            U(frame,12)==buffer && U(input)==SourceKey && IsTarget(U(input,4)),"calculator frame/input/buffer identity");
    }
    static string St0(Context c)
    {
        int top=(BitConverter.ToUInt16(c.Fx,2)>>11)&7;
        Check((c.Fx[4]&(1<<top))!=0,"FXSAVE ST0 empty at scalar return");
        return BitConverter.ToString(c.Fx,32,10).Replace("-","");
    }
    static uint HandleStep(Event ev,IntPtr h,Context c,ThreadState t)
    {
        uint tid=ev.Tid;
        uint[] next=t.Slots.ToArray();
        int slot=Array.IndexOf(next,c.Eip);
        bool isWrite=watchAddr!=0 && next[WatchSlot]==watchAddr && (c.D6&(1u<<WatchSlot))!=0;
        if(!isWrite)
        {
            if(slot<0 || c.Eip!=ev.ExceptionAddress || (c.D6&15)!=(1u<<slot)) return Pass;
            Check((c.D7&(1u<<(2*slot)))!=0 && c.Slots().SequenceEqual(next),"hit DR address/enable state");
        }
        else Check((c.D7&(1u<<(2*WatchSlot)))!=0 && ((c.D7>>(16+4*WatchSlot))&15)==13 && c.Slots().SequenceEqual(next),"watchpoint DR type/enable state");
        uint pc=c.Eip; if(slot>=0) next[slot]=0;
        string name="";
        var fields=Data();
        uint idx=selected==0?0u:callIndex;
        try
        {
            if(isWrite)
            {
                if(!synth) Check(At(watchActor,0xf54)==watchAddr,"watchpoint actor/address identity");
                uint newMask=U(watchAddr);
                uint writer=ResolveWriter(c.Eip);
                lastWrite[watchActor]=new WriteRec{writer=writer,writerNext=c.Eip,mask=newMask};
                uint abase=synth?synthActor:watchActor;
                var af=Data("m678",U(abase,0x678),"m5a8",U(abase,0x5a8),"m5ac",U(abase,0x5ac),
                    "m68c",U(abase,0x68c),"m20",U(abase,0x20),
                    "list",new uint[]{U(abase,0x67c),U(abase,0x680),U(abase,0x684),U(abase,0x688)});
                Line(trace,Data("tag","MASKWRITE","ms",clock.ElapsedMilliseconds,"tid",tid,"pc",c.Eip,"slot",WatchSlot,
                    "dr6",c.D6,"dr7",c.D7,"actor",watchActor,"addr",watchAddr,"mask",newMask,
                    "writer",writer,"writer_next",c.Eip,"writer_known",writer!=0,
                    "actor_fields",af,"call_idx",selected==0?0u:callIndex));
                ++hitCount;
                if(slot<0) { Arm(tid,h,t,next,"MASKWRITE"); return Go; }
            }
            if((shortMode||synth) && pc==Commit && commitStepAddr==0)
            {
                uint actor=c.Ecx;
                uint tgt=U(c.Esp);
                uint cid=synth?U(actor,4):actor;
                uint cmask=U(actor,0xf54), cap=U(actor,0x1504), tkey=U(tgt,4);
                object w=MaskSrc(cid);
                uint alife=lifeAddr!=0?U(lifeAddr):0;
                lastCommit[cid]=new CommitRec{mask=cmask,target=tkey,ap=cap,atkLife=alife,write=w};
                name="COMMIT"; fields=Data("actor",actor,"target_ptr",tgt,"mask",cmask,"target",tkey,"ap",cap,"atk_life",alife,"commit_src",w);
                commitStepAddr=pc+5; next[2]=commitStepAddr;
            }
            else if((shortMode||synth) && commitStepAddr!=0 && pc==commitStepAddr)
            {
                next[2]=Commit; commitStepAddr=0;
                name="COMMIT_RET"; fields=Data();
            }
            else if(synth)
            {
                if(pc==synthCall)
                {
                    uint pin=U(c.Esp,4);
                    var args=Words(pin);
                    selected=tid; callIndex++; idx=callIndex;
                    next[1]=0; next[0]=synthRet;
                    name="CALL_CALC"; fields=Data("input",args,"input_ptr",pin,"mask_src",MaskSrc((uint)args[0]),"commit",CommitSrc((uint)args[0]),"src_pos",new int[]{I(synthActor,0x604),I(synthActor,0x608)},"tgt_pos",new int[]{I(synthTarget,0x604),I(synthTarget,0x608)});
                }
                else if(pc==synthRet)
                {
                    Check(tid==selected,"synthetic return on unexpected thread");
                    selected=0; idx=callIndex;
                    name="RET_CALC"; fields=Data();
                    if(callIndex<MaxCalls) { next=new uint[4]; next[0]=synthCall; next[1]=watchAddr; next[2]=commitStepAddr!=0?commitStepAddr:Commit; }
                    else { next=new uint[4]; finished=clock.ElapsedMilliseconds; }
                }
                else throw new InvalidOperationException("unexpected synthetic PC");
            }
            else if(pc==Call)
            {
                uint pin=U(c.Esp), pout=U(c.Esp,4);
                Check(pin==c.Edx && pout==c.Eax && pin==At(c.Ebp,-0x790) && pout==At(c.Ebp,-0x77c),"caller operand addresses");
                var args=Words(pin);
                next[1]=shortMode?watchAddr:Ret;
                if(!ready || args[0]!=SourceKey || !IsTarget((uint)args[1]) || selected!=0 ||
                   (MaskFilter!=0 && (unchecked((uint)args[2])&0x1c0)!=MaskFilter))
                {
                    t.Ignored=true; t.Caller=c.Ebp; t.Stack=c.Esp;
                    if(shortMode) next[0]=Ret; else { next[2]=0; next[3]=0; }
                    if(awaitingPost.ContainsKey(tid)) { Note("POST_MISSING","tid",tid,"for_call",awaitingPost[tid].callIdx); awaitingPost.Remove(tid); }
                    name="SKIP_CALL"; fields=Data("input",args);
                }
                else
                {
                    selected=tid; caller=c.Ebp; callerStack=c.Esp; frame=At(c.Esp,-8); input=pin; buffer=pout;
                    callIndex++; idx=callIndex;
                    source=U(caller,-0x18); target=U(caller,-0x14);
                    Check(U(source,4)==SourceKey && U(target,4)==args[1],"caller actor keys"); CapturedKey=(uint)args[1];
                    if(At(source,0xf54)!=watchAddr) { watchAddr=At(source,0xf54); watchActor=source; lastWrite.Clear(); lastCommit.Clear(); Note("MASKWATCH_REBOUND","actor",source,"addr",watchAddr); }
                    bool branch=(unchecked((uint)args[2])&0x1c0)==0x100;
                    isBranch=branch;
                    preTarget=target; preLife=U(target,0x14fc); prePool=U(target,0x1500); preFlag=U(target,0xf58);
                    if(awaitingPost.ContainsKey(tid)) { Note("POST_MISSING","tid",tid,"for_call",awaitingPost[tid].callIdx); awaitingPost.Remove(tid); }
                    if(shortMode) next[0]=Ret; else { next[0]=branch?BranchE:Draw; if(branch) { next[2]=BranchQ; next[3]=EbpSample; } }
                    qSeen=false; ClearOtherThreads(tid,true);
                    name="CALL_CALC"; fields=Data("input",args,"input_ptr",input,"caller",caller,"call_esp",callerStack,"source",source,"target",target,
                        "chain",shortMode?"short":(branch?"branch":"draw"),"mask",args[2],"life_pre",preLife,"pool_pre",prePool,"flag_pre",preFlag,"src_pos",new int[]{I(source,0x604),I(source,0x608)},"tgt_pos",new int[]{I(target,0x604),I(target,0x608)},"mask_src",MaskSrc(source),"commit",CommitSrc(source));
                }
            }
            else if(pc==Ret && t.Ignored)
            {
                Check(c.Ebp==t.Caller && c.Esp==At(t.Stack,8),"unselected calculator return frame");
                t.Ignored=false; if(selected==0 && finished<0) { next[0]=Call; next[1]=GameWatch(); }
                name="SKIP_RET";
            }
            else
            {
                Check((tid==selected && frame!=0) || pc==DistA || pc==DistC || pc==PostApply,"unexpected invocation thread");
                if(pc!=Ret && !Internal(pc)) Bind(c);
                switch(pc)
                {
                    case Draw:
                    {
                        int low=I(frame,-0x8dc), high=I(frame,-0x8d8);
                        drawStack=c.Esp; willDraw=high>low;
                        Check(I(drawStack)==low && I(drawStack,4)==high,"actual RNG arguments disagree with frame slots");
                        Check(U(frame,-4)==source && U(frame,-0x14)==target && U(source,4)==SourceKey && U(target,4)==CapturedKey,"calculator actors disagree with caller");
                        uint teb=Teb(tid,t,h,c); index=U(TlsIndex); tls=Slot(teb,index);
                        uint? state=tls==0?(uint?)null:U(tls,0x14);
                        next[0]=DrawRet; if(willDraw) next[3]=Seed;
                        name="DRAW_BEGIN"; fields=Data("low",low,"high",high,"draw_esp",drawStack,"teb",teb,"tls_index",index,"tls",tls,"seed",state,
                            "row_index",I(frame,-0x38),"row_ptr",U(frame,-0x28),"range_mode",U(frame,-0x24));
                        break;
                    }
                    case Seed:
                    {
                        Check(willDraw && !seedSeen && c.Esp==At(drawStack,-0x34) && U(c.Esp)==RawRet && U(c.Esp,0x30)==DrawRet,"nested RNG frame");
                        uint live=Slot(Teb(tid,t,h,c),index);
                        Check(live==c.Eax && live!=0 && (tls==0 || tls==live),"TLS resolver pointer identity");
                        tls=live; seedSeen=true; next[3]=RawRet;
                        name="RNG_STEP"; fields=Data("tls",tls,"seed",U(tls,0x14),"rng_esp",c.Esp);
                        break;
                    }
                    case RawRet:
                        Check(seedSeen && c.Esp==At(drawStack,-0x30) && U(c.Esp,0x2c)==DrawRet,"raw RNG return stack");
                        rawSeen=true;
                        name="RAW_RNG_RETURN"; fields=Data("raw",c.Eax,"tls",tls,"state_after",U(tls,0x14)); break;
                    case DrawRet:
                        Check(c.Esp==drawStack && seedSeen==willDraw && rawSeen==willDraw,"range return or RNG substep missing");
                        uint liveTls=Slot(Teb(tid,t,h,c),index);
                        Check(liveTls==tls,"RNG TLS changed before range return");
                        if(isBranch) next[0]=CritPct; else { next[0]=FactorCall; next[2]=Config; next[3]=AttackGate; }
                        name="DRAW_RETURN"; fields=Data("result",unchecked((int)c.Eax),"tls",tls,"state_after",tls==0?(uint?)null:U(tls,0x14)); break;
                    case AttackGate:
                        if(isBranch) rollWindow=0;
                        if(c.Eax!=0) next[3]=Mod34Ret;
                        else if(isBranch) { next[0]=HitCfg; next[3]=0; }
                        name="ATTACK_GATE"; fields=Data("result",c.Eax); break;
                    case Scalar:
                        if(isBranch) next[0]=CritVal;
                        name="ATTACK_SCALAR"; fields=Data("st0_ext80",St0(c)); break;
                    case Mod34Ret:
                    {
                        next[3]=Scalar;
                        byte[] argBytes=Read(c.Esp,4), accBytes=Read(c.Esp+8,8);
                        name="MOD34_RET"; fields=Data("selector_u32",U(c.Esp,4),
                            "st0_ext80",St0(c),
                            "f32_arg_bits",BitConverter.ToUInt32(argBytes,0),
                            "f32_arg",BitConverter.ToSingle(argBytes,0),
                            "accumulator_before_f64",BitConverter.ToDouble(accBytes,0),
                            "esi_at_return",unchecked((int)c.Esi),
                            "edi_at_return",unchecked((int)c.Edi)); break;
                    }
                    case BranchQ:
                        qSeen=true; next[2]=BranchAlt; next[3]=RgHandle;
                        name="BRANCH_Q"; fields=Data(); break;
                    case BranchE:
                        next[0]=0; next[2]=0; next[3]=0;
                        name="BRANCH_E"; fields=Data("eax",unchecked((int)c.Eax),"q_seen",qSeen); break;
                    case BranchAlt:
                        ctx=U(frame,-0x10);
                        if(isBranch) next[0]=Sk6; else next[0]=Hv20;
                        next[2]=0; next[3]=0;
                        name="BRANCH_ALT"; fields=Data("ctx",ctx,"key",U(frame,-0xc)); break;
                    case EbpSample:
                        next[3]=Mod32Ret;
                        name="EBP_SAMPLE"; fields=Data("ebp_val",unchecked((int)c.Ebp),
                            "ebp28",unchecked((int)I(c.Ebp,0x28)),
                            "kind",unchecked((int)I(c.Ebp,4)),
                            "st0_acc",BitConverter.ToDouble(Read(c.Esp+0x1c,8),0),
                            "gate_global",unchecked((int)U(U(0x1407fc64),0x8c))); break;
                    case Mod32Ret:
                        next[3]=PArg;
                        // ESI survives 0x7fb0 (saved/restored): the per-actor
                        // modifier manager; +0x44/+0x48/+0x4C = rec array,
                        // count, active-bitmask (20B recs, id at +0).
                        name="MOD32_RET"; fields=Data("st0_mod",St0(c),
                            "esi_mgr",unchecked((int)c.Esi),
                            "rec_arr",unchecked((int)U(c.Esi,0x44)),
                            "rec_count",unchecked((int)I(c.Esi,0x48)),
                            "rec_mask",unchecked((int)U(c.Esi,0x4c))); break;
                    case PArg:
                        next[3]=PTest;
                        name="P_ARG"; fields=Data("f32_bits",U(c.Esp),
                            "f32",BitConverter.ToSingle(BitConverter.GetBytes(U(c.Esp)),0),
                            "edi_slot",unchecked((int)I(c.Esp,4))); break;
                    case PTest:
                        next[3]=0;
                        name="P_TEST"; fields=Data("eax",unchecked((int)c.Eax),
                            "zf",((c.Eflags&0x40)!=0)); break;
                    case Hv20:
                        next[0]=Hv1c;
                        name="H_V20"; fields=Data("u3",unchecked((int)c.Eax)); break;
                    case Hv1c:
                        next[0]=Hv24;
                        name="H_V1C"; fields=Data("u4",unchecked((int)c.Eax)); break;
                    case Hv24:
                        if(isBranch) next[0]=Row1; else next[0]=0;
                        name="H_V24"; fields=Data("l",unchecked((int)c.Eax)); break;
                    case RgHandle:
                        next[0]=RgF;
                        name="RG_HANDLE"; fields=Data("handle",unchecked((int)c.Eax)); break;
                    case RgF:
                        next[0]=RgRow; next[3]=RngRet;
                        name="RG_F"; fields=Data("f_ext80",St0(c)); break;
                    case RgRow:
                        if(c.Eax==0) { next[0]=RngRet; next[3]=0; }
                        else { rowptrR=c.Eax; next[0]=RgV; next[3]=0; }
                        name="RG_ROW"; fields=Data("row",unchecked((int)c.Eax),"empty_branch",c.Eax==0); break;
                    case RgV:
                        Check(c.Ebx==rowptrR,"range row pointer moved before coef read");
                        next[0]=RgG;
                        name="RG_V"; fields=Data("v",unchecked((int)c.Eax),"r1",I(rowptrR,0x84),"r2",I(rowptrR,0x88)); break;
                    case RgG:
                        next[0]=RgModLo;
                        name="RG_G"; fields=Data("g_ext80",St0(c)); break;
                    case RgModLo:
                        next[0]=RgModHi;
                        name="RG_MODLO"; fields=Data("f32_bits",U(c.Esp),
                            "f32",BitConverter.ToSingle(BitConverter.GetBytes(U(c.Esp)),0)); break;
                    case RgModHi:
                        next[0]=RngRet;
                        name="RG_MODHI"; fields=Data("f32_bits",U(c.Esp),
                            "f32",BitConverter.ToSingle(BitConverter.GetBytes(U(c.Esp)),0)); break;
                    case RngRet:
                        if(c.Eax==0) { next[0]=0; next[2]=0; next[3]=0; }
                        else next[0]=Draw;
                        name="RNG_RET"; fields=Data("ok",unchecked((int)c.Eax),"low",I(frame,-0x8dc),"high",I(frame,-0x8d8)); break;
                    case CritPct:
                        rollWindow=1; rollSeen=false; next[0]=AttackGate; next[3]=RollDraw;
                        name="CRIT_PCT"; fields=Data("pct",unchecked((int)c.Eax)); break;
                    case RollDraw:
                        Check(rollWindow!=0 && !rollSeen,"roll draw outside a sampled window");
                        rollSeen=true; next[3]=0;
                        name="ROLL_DRAW"; fields=Data("window",rollWindow==1?"crit":"def","raw",unchecked((int)c.Eax)); break;
                    case CritVal:
                        next[0]=HitCfg;
                        name="CRIT_VALUE"; fields=Data("value",unchecked((int)c.Eax)); break;
                    case HitCfg:
                        if(c.Edx!=0) next[0]=DefEntry; else { next[0]=DefVerdict; next[3]=DefPct; }
                        name="HIT_CONFIG"; fields=Data("edx",c.Edx,"value",I(frame,-0x8e4)); break;
                    case DefPct:
                        rollWindow=2; rollSeen=false; next[3]=RollDraw;
                        name="DEF_PCT"; fields=Data("pct",unchecked((int)c.Eax)); break;
                    case DefVerdict:
                        rollWindow=0; next[3]=0;
                        if(c.Eax==0) next[0]=DefEntry; else { next[0]=Early10; next[2]=0; }
                        name="DEF_VERDICT"; fields=Data("fired",unchecked((int)c.Eax)); break;
                    case DefEntry:
                        next[0]=0;
                        name="DEF_ENTRY"; fields=Data("value",I(frame,-0x8e4)); break;
                    case Early10:
                        name="EARLY_10"; fields=Data("flags",unchecked((int)I(frame,-0x8e8))); break;
                    case Sk6:
                        next[0]=St5a8;
                        name="A_SKILL6"; fields=Data("skill6",unchecked((int)c.Eax)); break;
                    case St5a8:
                        next[0]=Hv20;
                        name="A_STAT"; fields=Data("stat",unchecked((int)c.Eax)); break;
                    case Row1:
                        if(c.Eax==0) next[0]=Row2; else { rowptr1=c.Eax; next[0]=Coef1; }
                        name="A_ROW1"; fields=Data("row",unchecked((int)c.Eax),"empty_branch",c.Eax==0); break;
                    case Coef1:
                        Check(c.Edi==rowptr1,"alt row1 pointer moved before coef read");
                        next[0]=Row2;
                        name="A_COEF1"; fields=Data("coef",unchecked((int)c.Eax),"r",I(rowptr1,0x84)); break;
                    case Row2:
                        if(c.Eax==0) next[0]=Row3; else { rowptr2=c.Eax; next[0]=Coef2; }
                        name="A_ROW2"; fields=Data("row",unchecked((int)c.Eax),"empty_branch",c.Eax==0); break;
                    case Coef2:
                        Check(c.Ebx==rowptr2,"alt row2 pointer moved before coef read");
                        next[0]=Row3;
                        name="A_COEF2"; fields=Data("coef",unchecked((int)c.Eax),"r",I(rowptr2,0x84)); break;
                    case Row3:
                        if(c.Eax==0) next[0]=Mod13; else { rowptr3=c.Eax; next[0]=Coef3; }
                        name="A_ROW3"; fields=Data("row",unchecked((int)c.Eax),"empty_branch",c.Eax==0); break;
                    case Coef3:
                        Check(c.Ebx==rowptr3,"alt row3 pointer moved before coef read");
                        next[0]=Mod13;
                        name="A_COEF3"; fields=Data("coef",unchecked((int)c.Eax),"r",I(rowptr3,0x84)); break;
                    case Mod13:
                        next[0]=Factor100;
                        name="A_MOD13"; fields=Data("f32_bits",U(c.Esp),
                            "f32",BitConverter.ToSingle(BitConverter.GetBytes(U(c.Esp)),0)); break;
                    case Factor100:
                        next[0]=Add; next[2]=Config;
                        name="A_PERCENT"; fields=Data("percent",unchecked((int)c.Eax)); break;
                    case DistA:
                        Check(awaitingPost.ContainsKey(tid),"distribution point without a pending post");
                        next[3]=DistC;
                        name="DIST_A"; fields=Data("for_call",awaitingPost[tid].callIdx,
                            "a",I(c.Ebp,-0x278),"this2",U(c.Ebp,-0x14),
                            "target_match",U(c.Ebp,-0x14)==awaitingPost[tid].target); break;
                    case DistC:
                        Check(awaitingPost.ContainsKey(tid),"distribution point without a pending post");
                        next[3]=0;
                        name="DIST_C"; fields=Data("for_call",awaitingPost[tid].callIdx,"c",I(c.Ebp,-0x270)); break;
                    case PostApply:
                        Check(awaitingPost.ContainsKey(tid),"post-apply point without a pending post");
                        {
                            uint t2=U(c.Ebp,-0x14);
                            name="POST_APPLY"; fields=Data("for_call",awaitingPost[tid].callIdx,
                                "this2",t2,"target_match",t2==awaitingPost[tid].target,
                                "life_post",U(t2,0x14fc),"pool_post",U(t2,0x1500));
                            awaitingPost.Remove(tid);
                        }
                        next[2]=0; next[3]=0; break;
                    case FactorCall:
                        ctx=U(frame,-0x10); uint tkey=U(frame,-0xc); CapturedKey=tkey;
                        Check(ctx!=0 && IsTarget(tkey) && U(frame,-8)==SourceKey && (U(frame,-0x24)&0x1c0)==0x40,
                            "factor call identity/mask");
                        next[0]=F1; next[3]=Factor;
                        name="FACTOR_CALL"; fields=Data("ctx",ctx,"key",U(frame,-0xc),"mask",U(frame,-0x24)); break;
                    case F1:
                        Check(I(ctx,0x14)==CapturedKey,"factor ctx not bound to the call target key");
                        next[0]=F2;
                        name="F_LOOKUP6"; fields=Data("a",unchecked((int)c.Eax),"stat6",I(ctx,0x94),"bonus",I(ctx,0x1b0),
                            "c",I(ctx,0xc),"k14",I(ctx,0x14),"ctx_key",I(ctx,0x14),"vtable",U(ctx)); break;
                    case F2:
                        next[0]=F3;
                        name="F_BASE"; fields=Data("b",unchecked((int)c.Eax),"s54",I(ctx,0x54),"s170",I(ctx,0x170)); break;
                    case F3: next[0]=F4; name="F_V20"; fields=Data("u3",unchecked((int)c.Eax)); break;
                    case F4: next[0]=F5; name="F_V1C"; fields=Data("u4",unchecked((int)c.Eax)); break;
                    case F5: next[0]=F6; name="F_V24"; fields=Data("l",unchecked((int)c.Eax)); break;
                    case F6:
                    {
                        int row=unchecked((int)c.Eax);
                        next[0]=row==0?F12:F7;
                        name="F_ROW3"; fields=Data("row3",row,"empty_branch",row==0); break;
                    }
                    case F7: next[0]=F8; name="F_TERM3"; fields=Data("i3",unchecked((int)c.Eax),"r3",unchecked((int)c.Edx)); break;
                    case F8: next[0]=F9; name="F_ROW4"; fields=Data("row4",unchecked((int)c.Eax)); break;
                    case F9: next[0]=F10; name="F_TERM4"; fields=Data("i4",unchecked((int)c.Eax),"r4",unchecked((int)U(c.Ebx,0x7c))); break;
                    case F10: next[0]=F11; name="F_ROWL"; fields=Data("rowl",unchecked((int)c.Eax)); break;
                    case F11: next[0]=F12; name="F_TERML"; fields=Data("il",unchecked((int)c.Eax),"rl",unchecked((int)U(c.Ebx,0x7c))); break;
                    case F12: next[0]=F13; name="F_X"; fields=Data("x_bits",U(c.Esp)); break;
                    case F13: next[0]=F14; name="F_H"; fields=Data("h_bits",U(c.Esp)); break;
                    case F14: next[0]=0; name="F_P"; fields=Data("p",unchecked((int)c.Eax)); break;
                    case Factor:
                        next[0]=Add; next[3]=0;
                        name="FACTOR_RETURN"; fields=Data("factor",unchecked((int)c.Eax),"base_check",I(frame,-0x8e4),"mask",U(frame,-0x24)); break;
                    case Config:
                        lastCfg=c.Edx;
                        Check(((c.Eflags&0x40)!=0)==(lastCfg==0),"optional config ZF");
                        next[2]=lastCfg==0?Round:TargetFlag;
                        name="CONFIG_GATE"; fields=Data("edx",lastCfg); break;
                    case TargetFlag:
                        Check(lastCfg!=0,"target modifier called without config gate");
                        next[2]=Round;
                        name="TARGET_FLAG"; fields=Data("al",c.Eax&255); break;
                    case Round:
                        name="FACTOR_ROUND"; fields=Data("f32_bits",U(c.Esp)); break;
                    case Add:
                        int extra=I(frame,-0x24);
                        Check(unchecked((int)c.Eax)==extra,"reaching addend EAX differs from stack slot");
                        next[0]=Store;
                        name="FINAL_ADD"; fields=Data("addend",extra,"eax",unchecked((int)c.Eax),"rounded_check",I(frame,-0x8e4)); break;
                    case Store:
                        Check(c.Eax==buffer && U(buffer)==SourceKey && U(buffer,4)==CapturedKey,"pre-store output pointer/header");
                        storeSeen=true;
                        name="OUTPUT_STORE";
                        Line(outcomes,Data("tag",name,"tid",tid,"frame",frame,"buffer",buffer,"pending",unchecked((int)c.Esi),"call_idx",callIndex));
                        break;
                    case Ret:
                        Check(c.Ebp==caller && c.Esp==At(callerStack,8) && U(input)==SourceKey && U(input,4)==CapturedKey && U(caller,-0x14)==target && U(target,4)==CapturedKey,"return caller frame/input/target");
                        idx=callIndex;
                        var result=(c.Eax&255)==0?null:Words(buffer);
                        eventValid=result!=null && result[0]==SourceKey && result[1]==CapturedKey;
                        Check(result==null || eventValid,"returned event source/target mismatch");
                        name="RET_CALC"; fields=Data("al",c.Eax&255,"caller",caller,"store_seen",storeSeen,"event_valid",eventValid);
                        Line(outcomes,Data("tag",name,"tid",tid,"frame",frame,"buffer",buffer,"event",result,"call_idx",callIndex));
                        if(!shortMode) awaitingPost[tid]=new PostRec{callIdx=callIndex,target=target};
                        if(callIndex<MaxCalls)
                        {
                            selected=0; caller=callerStack=frame=input=buffer=source=target=drawStack=tls=index=0;
                            willDraw=seedSeen=rawSeen=false; lastCfg=0; storeSeen=eventValid=false;
                            ctx=0; CapturedKey=0; qSeen=false;
                            isBranch=false; rollWindow=0; rollSeen=false;
                            rowptrR=rowptr1=rowptr2=rowptr3=0; preTarget=preLife=prePool=preFlag=0;
                            next=new uint[4]; next[0]=Call; next[1]=GameWatch(); if(commitStepAddr!=0)next[2]=commitStepAddr; else if(shortMode)next[2]=Commit; if(!shortMode){next[2]=PostApply; next[3]=DistA;}
                        }
                        else
                        {
                            next=new uint[4]; if(!shortMode){next[2]=PostApply; next[3]=DistA;}
                            finished=clock.ElapsedMilliseconds;
                        }
                        break;
                    default: throw new InvalidOperationException("unexpected PC");
                }
            }
            fields.Add("call_idx",idx);
            fields.Add("tid",tid); fields.Add("pc",pc); fields.Add("slot",slot); fields.Add("dr6",c.D6); fields.Add("dr7",c.D7);
            fields.Add("frame",frame); fields.Add("ebp",c.Ebp); fields.Add("esp",c.Esp); fields.Add("buffer",buffer); fields.Add("cw",c.Cw());
            fields.Add("tag",name); fields.Add("ms",clock.ElapsedMilliseconds);
            Line(trace,fields); ++hitCount;
            Arm(tid,h,t,next,name);
        }
        catch
        {
            Arm(tid,h,t,new uint[4],"ABORT");
            throw;
        }
        return Go;
    }

    static bool Internal(uint pc)
    {
        return pc==F1||pc==F2||pc==F3||pc==F4||pc==F5||pc==F6||pc==F7||pc==F8||pc==F9||pc==F10||pc==F11||pc==F12||pc==F13||pc==F14||
            pc==Hv20||pc==Hv1c||pc==Hv24||
            pc==RgHandle||pc==RgF||pc==RgRow||pc==RgV||pc==RgG||pc==RgModLo||pc==RgModHi||pc==RollDraw||
            pc==Sk6||pc==St5a8||pc==Row1||pc==Coef1||pc==Row2||pc==Coef2||pc==Row3||pc==Coef3||pc==Mod13||
            pc==DistA||pc==DistC||pc==PostApply||pc==EbpSample||pc==Mod32Ret||pc==Mod34Ret;
    }

    static uint[] ReadyActors()
    {
        try
        {
            uint watch = TargetKey!=0 ? TargetKey : WatchKey;
            uint hi = SourceKey>watch ? SourceKey : watch;
            uint world=U(0x14088dc4); if(world==0 || U(world,0x256c)<=hi) return null;
            uint table=U(world,0x2564), bitmap=U(U(world,0x2568));
            if(table==0 || bitmap==0) return null;
            byte[] bits=Read(bitmap,(int)(hi/8)+1);
            if((bits[SourceKey/8]&(1<<(int)(SourceKey%8)))==0) return null;
            if((bits[watch/8]&(1<<(int)(watch%8)))==0) return null;
            uint s=U(table,(int)SourceKey*4), t=U(table,(int)watch*4);
            if(U(s,4)!=SourceKey || U(t,4)!=watch || (U(s,0x14)&2)==0 || (U(t,0x14)&2)==0 || I(t,0x14fc)<=0) return null;
            return new []{world,table,s,t};
        }
        catch(System.ComponentModel.Win32Exception) { return null; }
    }
    static void Capture(Process p,string points,int seconds)
    {
        uint pid=(uint)p.Id;
        process=p.Handle;
        if(mode=="game"||mode=="short")
        {
            foreach(string l in File.ReadLines(points))
            {
                string[] x=l.Split(' ');
                uint addr=Convert.ToUInt32(x[0],16); byte[] bytes=Bytes(x[1]);
                Check(Read(addr,bytes.Length).SequenceEqual(bytes),"runtime instruction bytes @"+x[0]);
            }
        }
        Win(DebugActiveProcess(pid),"DebugActiveProcess"); attached=true;
        try
        {
            Win(DebugSetProcessKillOnExit(false),"DebugSetProcessKillOnExit(false)");
            uint[] previous=null;
            bool signaledLoad=false;
            while(clock.ElapsedMilliseconds<seconds*1000L || finished>=0)
            {
                if(File.Exists(Path.GetFullPath(Path.Combine(folder,"..","..","opencode-control","STOP"))) && (mode=="game"||mode=="short")) break;
                if(File.Exists(Path.Combine(folder,"stop.request"))) { stopRequested=true; Note("STOPPED","pid",pid); break; }
                if(finished>=0 && clock.ElapsedMilliseconds-finished>=(mode=="game"?5000:150)) break;
                Event ev;
                if(!WaitForDebugEvent(out ev,150))
                {
                    int error=Marshal.GetLastWin32Error();
                    if(error!=121) throw new System.ComponentModel.Win32Exception(error,"WaitForDebugEvent");
                    if(!ready && threads.Count!=0 && attachBreak && finished<0)
                    {
                        if(mode=="game" && !signaledLoad)
                        {
                            signaledLoad=true;
                            Note("SCENE_CONFIRMATION_REQUIRED","pid",pid);
                            Console.WriteLine("C490_SCENE: confirm the intended disposable scene; wait for C490_READY before input.");
                        }
                        var actors=(mode=="game"||mode=="short")?ReadyActors():new uint[]{0};
                        if(actors!=null && previous!=null && actors.SequenceEqual(previous))
                        {
                            ready=true;
                            Note("READY","pid",pid,"actors",actors,"thread_count",threads.Count,"wait_error",error);
                            File.WriteAllText(Path.Combine(folder,"ready.json"),json.Serialize(Data("pid",pid,"actors",actors,"mode",mode,"wait_error",error)));
                            Console.WriteLine("C490_READY: "+pid);
                        }
                        previous=actors;
                    }
                    continue;
                }
                uint disposition=Go;
                try
                {
                    Check(ev.Pid==pid,"foreign debug event");
                    if(ev.Code==3)
                    {
                        if(ev.File!=IntPtr.Zero) CloseHandle(ev.File);
                        Install(ev.Tid,ev.FirstThread,ev.FirstTeb);
                    }
                    else if(ev.Code==2) Install(ev.Tid,ev.NewThread,ev.ThreadTeb);
                    else if(ev.Code==4)
                    {
                        threads.Remove(ev.Tid);
                        Check(ev.Tid!=selected || finished>=0,"selected thread exited before return");
                    }
                    else if(ev.Code==6 && ev.File!=IntPtr.Zero) CloseHandle(ev.File);
                    else if(ev.Code==1)
                    {
                        if(ev.ExceptionCode==0x80000003 && ev.FirstChance!=0 && !attachBreak) attachBreak=true;
                        else if(ev.ExceptionCode==0x80000004 && ev.FirstChance!=0)
                        {
                            disposition=Pass;
                            ThreadState t;
                            if(threads.TryGetValue(ev.Tid,out t))
                            {
                                IntPtr h=OpenThread(GetSet,false,ev.Tid);
                                Win(h!=IntPtr.Zero,"OpenThread hit");
                                try
                                {
                                    var c=Get(h);
                                    bool exec=c.Eip==ev.ExceptionAddress && t.Slots.Contains(c.Eip) && (c.D6&15)==(1u<<Array.IndexOf(t.Slots,c.Eip));
                                    bool wtr=watchAddr!=0 && t.Slots[WatchSlot]==watchAddr && (c.D6&(1u<<WatchSlot))!=0;
                                    if(exec || wtr) disposition=HandleStep(ev,h,c,t);
                                }
                                finally { CloseHandle(h); }
                            }
                        }
                        else disposition=Pass;
                        if(disposition==Pass) Note("FORWARDED_EXCEPTION","code",ev.ExceptionCode,"address",ev.ExceptionAddress,"tid",ev.Tid,"first",ev.FirstChance);
                    }
                    else if(ev.Code==5) { threads.Clear(); attached=false; }
                }
                finally { Win(ContinueDebugEvent(pid,ev.Tid,disposition),"ContinueDebugEvent"); }
                if(!attached) break;
            }
        }
        finally
        {
            if(attached)
            {
                try { ClearOtherThreads(0,false); }
                finally { Win(DebugActiveProcessStop(pid),"DebugActiveProcessStop"); attached=false; Note("DETACHED","pid",pid,"alive",!p.HasExited); }
            }
        }
        Note("END","ready",ready,"tid",selected,"calc_return",finished>=0,"event_valid",eventValid,"hit_count",hitCount,"process_alive",!p.HasExited,
             "after_return_ms",finished>=0?clock.ElapsedMilliseconds-finished:0,"stopped",stopRequested);
        if(stopRequested) return;
        Check(finished>=0,"no selected calculator returned in bounded observation");
    }

    static uint ParseHex(string s)
    {
        if(s.StartsWith("0x") || s.StartsWith("0X")) s=s.Substring(2);
        return Convert.ToUInt32(s,16);
    }

    static byte[] Bytes(string hex)
    {
        var b=new byte[hex.Length/2];
        for(int i=0;i<b.Length;i++) b[i]=Convert.ToByte(hex.Substring(2*i,2),16);
        return b;
    }
    static void Emit(uint addr,byte[] bytes) { Marshal.Copy(bytes,0,Ptr(addr),bytes.Length); }
    static void Emit(uint addr,string hex) { Emit(addr,Bytes(hex)); }
    static void Put(uint addr,uint dword) { Marshal.WriteInt32(Ptr(addr),unchecked((int)dword)); }
    static void AddInt(List<byte> l,int i) { l.AddRange(BitConverter.GetBytes(i)); }
    static void MovLocal(List<byte> l,int offset,int value) { l.Add(0xc7); l.Add(0x85); AddInt(l,offset); AddInt(l,value); }
    static void JmpTo(uint at,uint target)
    {
        int rel=unchecked((int)(target-at-5));
        var b=new byte[5]; b[0]=0xe9; BitConverter.GetBytes(rel).CopyTo(b,1); Emit(at,b);
    }
    // Controlled factor path: each sampled PC sets the NEXT sample's values, so a
    // breakpoint firing before the instruction reads the intended value.
    static void Trampoline(string which)
    {
        const uint fctx=0x1409c000, fvt=0x1409d000, frow=0x1409e000;
        Put(fctx,fvt); Put(fctx+0x14,CtxKey(which)); Put(fctx+0xc,0); Put(fctx+0x54,10);
        Put(fctx+0x94,6); Put(fctx+0x170,0); Put(fctx+0x1b0,0);
        Put(fvt+0x1c,0x1409f000); Put(fvt+0x20,0x1409f010); Put(fvt+0x24,0x1409f020);
        Put(fvt+0x28,0x1409f030); Put(fvt+0x2c,0x1409f040);
        Put(frow+0x7c,50);
        Emit(0x1409f000,"b807000000c20400");
        Emit(0x1409f010,"b805000000c20400");
        Emit(0x1409f020,"b809000000c20400");
        Emit(0x1409f030,"b800e00914c20400");
        Emit(0x1409f040,"b864000000c20400");
        Emit(0x1400a870,"b806000000"); JmpTo(0x1400a875,0x1400a894);
        Emit(0x1400a894,"b80a000000"); JmpTo(0x1400a899,0x1400a89e);
        Emit(0x1400a89e,"b805000000"); JmpTo(0x1400a8a3,0x1400a8c2);
        Emit(0x1400a8c2,"b807000000"); JmpTo(0x1400a8c7,0x1400a8cc);
        Emit(0x1400a8cc,"b809000000"); JmpTo(0x1400a8d1,0x1400a8d6);
        if(which=="empty"||which=="empty7"||which=="empty31") { Emit(0x1400a8d6,"b800000000"); JmpTo(0x1400a8db,0x1400a8ec); }
        else { Emit(0x1400a8d6,"b800e00914"); JmpTo(0x1400a8db,0x1400a8ec); }
        if(which=="empty"||which=="empty7"||which=="empty31") { Emit(0x1400a8ec,"b800000000"); JmpTo(0x1400a8f1,0x1400a9ae); }
        else { Emit(0x1400a8ec,"b864000000ba32000000"); JmpTo(0x1400a8f6,0x1400a904); }
        Emit(0x1400a904,"b800e00914"); JmpTo(0x1400a909,0x1400a936);
        Emit(0x1400a936,"b864000000ba32000000"); JmpTo(0x1400a940,0x1400a95e);
        Emit(0x1400a95e,"b800e00914"); JmpTo(0x1400a963,0x1400a982);
        Emit(0x1400a982,"b864000000ba32000000"); JmpTo(0x1400a98c,0x1400a9ae);
        Emit(0x1400a9ae,"c704244000f040"); JmpTo(0x1400a9b5,0x1400a9dc);
        Emit(0x1400a9dc,"c7042440f0003f"); JmpTo(0x1400a9e3,0x1400a9ee);
        Emit(0x1400a9ee,"b816000000");
        Emit(0x1400a9f3,"c70424f8690514b816000000c20400");
    }
    static void Jmp(List<byte> l,uint start,uint targetPc) { l.Add(0xe9); AddInt(l,unchecked((int)(targetPc-start-(uint)l.Count-4))); }
    static void StubInt(uint pos,int value,int pop)
    {
        Emit(pos,"b8"); Put(pos+1,unchecked((uint)value)); Emit(pos+5,pop==0?"c3":"c20400");
    }
    static void Fixture(string which,string segments)
    {
        Check(which=="full" || which=="flat" || which=="early" || which=="empty" || which=="full7" || which=="empty7" || which=="badctx" || which=="full31" || which=="empty31" || which=="badctx31","fixture case");
        const uint baseAddr=0x14000000, src=0x14094000, dst=0x14097000, tlsState=0x1409b000;
        Win(VirtualAlloc(Ptr(baseAddr),0xa0000,0x3000,0x40)==Ptr(baseAddr),"fixture-only executable allocation");
        foreach(string segment in File.ReadLines(segments))
        {
            var x=segment.Split(' '); Emit(Convert.ToUInt32(x[0],16),x[1]);
        }
        const uint ingress=0x1401bb00;
        bool full=which=="full" || which=="full7" || which=="full31", early=which=="early";
        int low=full?2:9, high=full?7:9;
        uint tlsSlot=TlsAlloc(); Win(tlsSlot!=uint.MaxValue,"fixture TlsAlloc");
        Win(TlsSetValue(tlsSlot,Ptr(tlsState)),"fixture TlsSetValue");
        Put(TlsIndex,tlsSlot); Put(tlsState+0x14,0x12345678);
        StubInt(0x1406ec31,(int)tlsState,0);
        Put(src+4,Src(which)); Put(dst+4,Tgt(which));
        var l=new List<byte>(Bytes("558bec81ecb0070000"));
        MovLocal(l,-0x18,(int)src); MovLocal(l,-0x14,(int)dst);
        MovLocal(l,-0x790,(int)Src(which)); MovLocal(l,-0x78c,(int)Tgt(which)); MovLocal(l,-0x788,64); MovLocal(l,-0x784,0); MovLocal(l,-0x780,3);
        Jmp(l,ingress,0x1401bd2d); Emit(ingress,l.ToArray()); Emit(Ret,"c9c3");
        l.Clear();
        foreach(var pair in new[]{new[]{-4,(int)src},new[]{-8,(int)Src(which)},new[]{-0xc,(int)Tgt(which)},new[]{-0x10,(int)0x1409c000},new[]{-0x14,(int)dst},new[]{-0x38,-1},new[]{-0x28,0},new[]{-0x24,0x40},
                                 new[]{-0x8f0,(int)Src(which)},new[]{-0x8ec,(int)Tgt(which)},new[]{-0x8e8,0x40},new[]{-0x8e0,3},new[]{-0x8dc,low},new[]{-0x8d8,high}})
            MovLocal(l,pair[0],pair[1]);
        Jmp(l,0x14055c6d,0x140568e7); Emit(0x14055c6d,l.ToArray());
        StubInt(0x1400bb04,1,4); StubInt(0x14006288,full||early?1:0,0);
        Emit(0x1400bbf4,"d90520b00914c20400"); Put(tlsState+0x20,0x3fc00000); // ST0 = 1.5
        StubInt(0x1400ca4c,1,4); StubInt(0x1400dfe8,0x20,4); Trampoline(which);
        Put(0x1407fb60,tlsState+0x100); Put(tlsState+0x18c,early?0u:1u);
        Put(0x1407fc64,tlsState+0x200); Put(tlsState+0x28c,full?1u:0u);
        l.Clear(); MovLocal(l,-0x24,full?3:-20); MovLocal(l,-0x8e8,full?0x443:0x441);
        Jmp(l,0x14056a5e,0x14056dbc); Emit(0x14056a5e,l.ToArray());
        // Bounded miss alternative, after the draw and before FACTOR_RETURN.
        string tk=BitConverter.ToString(BitConverter.GetBytes(Tgt(which))).Replace("-","").ToLowerInvariant();
        l=new List<byte>(Bytes("8b450cc70016000000c74004"+tk+"c7400844000000c7400c00000000c7401003000000"));
        Jmp(l,0x14056e27,0x14056e13); Emit(0x14056e27,l.ToArray());
        Console.WriteLine("FIXTURE_ARMABLE tid="+GetCurrentThreadId()+" case="+which);
        File.WriteAllText(Path.Combine(folder,"fixture.json"),json.Serialize(Data("tid",GetCurrentThreadId(),"seed",0x12345678,"tls",tlsState,"tls_index",tlsSlot,"case",which)));
        var timer=Stopwatch.StartNew();
        while(!File.Exists(Path.Combine(folder,"ready.json")) && timer.ElapsedMilliseconds<8000) Thread.Sleep(20);
        Check(timer.ElapsedMilliseconds<8000,"fixture timed out before observer readiness");
        var invoke=(FixtureCall)Marshal.GetDelegateForFunctionPointer(Ptr(ingress),typeof(FixtureCall));
        Check(invoke()==1,"fixture did not return normally");
        Thread.Sleep(450);
    }
    public static int Main(string[] args)
    {
        try
        {
            Check(IntPtr.Size==4 && Marshal.SizeOf(typeof(Context))==716 && Marshal.SizeOf(typeof(Event))==96,"Win32 ABI");
            folder=Path.GetFullPath(args[1]); mode=args[0]; clock.Start();
            if(mode=="fixture") { Fixture(args[2],args[3]); return 0; }
            synth=mode=="synth"; shortMode=mode=="short"; Check(mode=="test" || mode=="game" || synth || shortMode,"capture mode");
            using(trace=new StreamWriter(Path.Combine(folder,"hits.jsonl")))
            using(outcomes=new StreamWriter(Path.Combine(folder,"output.jsonl")))
            using(var targetProcess=Process.GetProcessById(int.Parse(args[2])))
            {
                trace.AutoFlush=true; outcomes.AutoFlush=true;
                if(args.Length>5) TargetKey=uint.Parse(args[5]);
                if(args.Length>6) SourceKey=uint.Parse(args[6]);
                if(args.Length>7) WatchKey=uint.Parse(args[7]);
                if(args.Length>8) MaskFilter=uint.Parse(args[8]);
                if(args.Length>9) MaxCalls=uint.Parse(args[9]);
                if(MaxCalls==0) MaxCalls=1;
                if(!synth && args.Length>10) lifeAddr=ParseHex(args[10]);
                if(synth)
                {
                    Check(args.Length>13,"synthetic argv: call ret watch writers");
                    Check(args.Length>14,"synthetic argv: call ret watch writers commit");
                    Check(args.Length>15,"synthetic argv: call ret watch writers commit actor");
                    synthCall=ParseHex(args[10]); synthRet=ParseHex(args[11]); watchAddr=ParseHex(args[12]); Commit=ParseHex(args[14]);
                    synthActor=ParseHex(args[15]);
                    if(args.Length>16) lifeAddr=ParseHex(args[16]);
                    if(args.Length>17) synthTarget=ParseHex(args[17]);
                    watchActor=SourceKey;
                    Check(synthCall!=0 && synthRet!=0 && watchAddr!=0 && Commit!=0 && synthActor!=0 && synthCall!=synthRet && synthRet!=watchAddr && synthCall!=watchAddr && Commit!=synthCall && Commit!=synthRet && Commit!=watchAddr && synthActor!=synthCall && synthActor!=synthRet && synthActor!=Commit,"synthetic addresses distinct");
                    writerLens.Clear();
                    foreach(string w in args[13].Split(','))
                    {
                        string[] kv=w.Split(':');
                        writerLens.Add(ParseHex(kv[0]),uint.Parse(kv[1]));
                    }
                    Check(writerLens.Count>0,"synthetic writer table empty");
                }
                try { Capture(targetProcess,args[3],int.Parse(args[4])); }
                catch(Exception e) { Note("ABORT","message",e.ToString()); throw; }
            }
            return 0;
        }
        catch(Exception e) { Console.Error.WriteLine(e); return 1; }
    }
}
