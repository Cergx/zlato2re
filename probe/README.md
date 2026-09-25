# x86 native probe

This directory is the only ABI-sensitive part of the lab. Build it as Win32/x86. It may use `__thiscall`, vtables, packed layouts, and in-process hooks.

## Current status

`TraceRecorder` is a real JSONL serialization helper and compile target. It is not yet attached to Client.dll hooks. The first native milestone remains registration/comparator/dispatch capture; no native trace is claimed until an authorized runtime supplies those callbacks.

## Recorder contract

The probe must emit JSONL conforming to `TRACE_SCHEMA.md`. Record stable ordinals/resource ids and normalized field snapshots. Raw pointers are diagnostic only.

Required hook milestones:

1. drawable registration;
2. comparator entry/return;
3. phase-7 dispatch;
4. `0x1202e410` entry/arguments;
5. `0x1202c6f0` entry/arguments;
6. bounded door object memory windows.

Do not patch renderer behavior. Do not use the recorder to infer semantics from altered output.

## Build boundary

Probe code may include Windows headers and x86 ABI declarations. It must write platform-neutral trace records so `replay/` can run on any host.
