# Trace schema v1

JSONL is intentionally dependency-free. One object per line. `schema` is always `zlato2re.trace.v1`.

## Metadata

```json
{"schema":"zlato2re.trace.v1","type":"metadata","run":"...","fixture":"l1_3-door-254-110","binary_sha256":"...","camera":{"x":0,"y":0},"viewport":{"width":640,"height":480},"door_state":"closed","frame":123}
```

## Registration

```json
{"schema":"zlato2re.trace.v1","type":"registration","ordinal":17,"resource_id":"...","kind":4,"raw_pointer":"0x...","object_size":1792,"snapshot":{"14":4,"198":"0x...","6cc":1234}}
```

`ordinal` and `resource_id` are stable identity fields. `raw_pointer` is diagnostic.

## Comparator

```json
{"schema":"zlato2re.trace.v1","type":"compare","left_ordinal":17,"right_ordinal":22,"left_kind":4,"right_kind":2,"left_key":1234,"right_key":987,"result":1,"source":"0x1202bbdc"}
```

## Dispatch

```json
{"schema":"zlato2re.trace.v1","type":"dispatch","phase":7,"ordinal":17,"kind":4,"entry":"0x1202e410","args":["..."],"snapshot":{"198":"0x...","6cc":1234}}
```

## Blitter call

```json
{"schema":"zlato2re.trace.v1","type":"blit","caller":"0x1202e410","entry":"0x1202c6f0","mode":4,"ordinal":17,"resource_id":"...","source_rect":{"x":0,"y":0,"w":24,"h":18},"dest_rect":{"x":0,"y":0,"w":24,"h":18},"flags":0}
```

## Object window

```json
{"schema":"zlato2re.trace.v1","type":"object_window","ordinal":17,"base":"0x...","offset":0,"bytes":"...","fields":{"14":4,"1c":987,"198":"0x...","6cc":1234}}
```
