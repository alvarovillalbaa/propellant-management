"""Read-only raw-payload diagnostic; preserves the native compressed-byte failure."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(OWNER/'scripts'))
import common
import study

checks=[]


def compare(path,value,check=False):
    if not check:
        raise ValueError('diagnostic permits read-only comparison only')
    target=OWNER/path;raw=common.encoded(value);previous=target.read_bytes()
    payload=gzip.decompress(previous) if target.suffix=='.gz' else previous
    compressed=gzip.compress(raw,mtime=0) if target.suffix=='.gz' else raw
    checks.append({'path':path,'computed_raw_sha256':hashlib.sha256(raw).hexdigest(),
                   'stored_raw_sha256':hashlib.sha256(payload).hexdigest(),
                   'raw_payload_equal':raw==payload,'compressed_bytes_equal':compressed==previous,
                   'stored_bytes':len(previous),'current_default_compressed_bytes':len(compressed)})
    if raw!=payload:
        raise ValueError('decompressed numerical payload differs')


study.write=compare
study.run('main-v2',True)
record={'status':'PASS_DECOMPRESSED_PAYLOAD_ONLY','runtime':sys.version,'checks':checks,
        'native_compressed_byte_replay_failure_retained':'closing-ramp-native-checks.json',
        'source_or_threshold_changed':False,'native_byte_replay_promoted_to_pass':False}
with (Path(__file__).parent/'closing-ramp-native-payload-diagnostic.json').open('x') as f:
    json.dump(record,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(record))
