from pathlib import Path
import sys,json,tempfile,shutil
from unittest.mock import patch
sys.path.insert(0,'tools')
import prepare_equipment23a as prep
with tempfile.TemporaryDirectory() as d:
    root=Path(d);folder=root/'actor23-full-20261205';folder.mkdir()
    rows=json.loads(Path('actor-fixture/manifest-expanded.json').read_text())
    (folder/'manifest.json').write_text(json.dumps(rows));(folder/'preview.png').touch()
    report=dict(schema=3,full=True,status='complete',frames=len(rows),missing_core=[],omitted_meshes=[])
    (folder/'render-report.json').write_text(json.dumps(report))
    shutil.copy2('actor12-expanded-test.pzh',root/'actors12.pzh')
    with patch.object(prep,'pack',side_effect=AssertionError('must not repack')),patch.object(prep.subprocess,'run',side_effect=AssertionError('must not rerender')):
        assert prep.run(root,check=True)==folder
        assert prep.run(root)==folder
        report['frames']-=1;(folder/'render-report.json').write_text(json.dumps(report))
        for check in (True,False):
            try:prep.run(root,check=check)
            except ValueError:pass
            else:raise AssertionError('mismatched report accepted')
    assert not list(root.glob('actors12-before-*'))
print('PASS: verified completed atlas reuse, no rerender/repack, invalid report rejection and missing-report protection')
