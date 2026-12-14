"""Read-only postcapture diagnostic; the original compressed-byte guard remains."""
import gzip
import hashlib
import importlib.util
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/acoustic-line-v1'
sys.path.insert(0,str(STAGE));import common
FREEZE='df35b0fb772f9846bdba83dcf399f9cb5b7cad4feeb9cbd18a77b71e5d462ceb'
LEDGER='67d81e286085dc32528811bbf8ba2b4f8879758fd59825efa8bb68887c36f705'

def main():
    common.checked(FREEZE);path=OWNER/'results/main-v2/ledger.json.gz'
    if common.sha(path)!=LEDGER:raise ValueError('frozen raw ledger differs')
    spec=importlib.util.spec_from_file_location('_ae08_original_record_io',OWNER/'scripts/common.py')
    original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
    original.check_freeze('main-v2')
    from propellant_management import simulate
    cases=original.read('data/main-v2-cases.json.gz');protocol=original.read('experiments/main-v2-protocol.json')
    # Reconstruct the source-bound study record without patching or invoking
    # its write/check function; no old source or payload is modified.
    rows=[simulate(case,model,policy) for case in cases for model,policy in protocol['arms']]
    outside=[simulate(case,'reference','observer') for case in original.read('data/out-of-domain-cases.json')]
    payload=original.encoded({'protocol_id':protocol['protocol_id'],'runs':rows,'out_of_domain':outside})
    raw=path.read_bytes();decoded=gzip.decompress(raw)
    if decoded!=payload:raise AssertionError('computed uncompressed scientific payload differs')
    recompressed=gzip.compress(payload,mtime=0)
    offsets=[i for i,(a,b) in enumerate(zip(raw,recompressed)) if a!=b]
    if len(raw)!=len(recompressed) or offsets not in ([],[9]):raise AssertionError('difference is not isolated gzip OS header metadata')
    if offsets and raw[9]!=255:raise AssertionError('unexpected stored gzip OS header')
    result={'schema_version':'ae08/native-ledger-payload-diagnostic/1.0.0','status':'PASS_payload_comparison_only',
            'scope':'New read-only diagnostic;does not relabel the original Python3.12compressed-byte replay refusal as a pass.',
            'python_version':sys.version.split()[0],'frozen_raw_ledger_sha256':LEDGER,'decoded_payload_sha256':hashlib.sha256(decoded).hexdigest(),
            'computed_payload_sha256':hashlib.sha256(payload).hexdigest(),'uncompressed_bytes':len(payload),
            'stored_gzip_header':list(raw[:10]),'computed_gzip_header':list(recompressed[:10]),'different_byte_offsets':offsets,
            'computed_runs':len(rows),'out_of_domain_probes':len(outside),'raw_gzip_equal':raw==recompressed,
            'original_runner_or_byte_guard_changed':False,'source_or_old_payload_written':False,
            'diagnostic_source_sha256':common.sha(Path(__file__)),'new_physical_evidence':False}
    common.write(OWNER/'docs/results/2026/11-19/acoustic-line-native-payload-python312.json',result)
    print({k:result[k] for k in ('status','python_version','computed_runs','different_byte_offsets','decoded_payload_sha256')})

if __name__=='__main__':main()
