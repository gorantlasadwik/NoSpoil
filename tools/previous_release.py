"""Stage only hash-verified public 0.6.0 files for upgrade trials."""
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256
import sys

sums={
 'desktop':'8d78712abf95a778803507691f7e516655732350e537401c54116688b0fab722',
 'extension':'151576eb26a57ace93a607ba22ff5961d6b857149e9a02428e00154d5753bd03',
 'jobs':'81b7a90a4fc4e056146653d422ee1dcc8939d722e8b7e2b94b5f6cb8a92ba05b',
 'companion':'0e58fb763795d7168e7a07216bf3a40b214b9a84259793c6305230feb70282ba',
 'debian':'210182dd2af28c4624f58011d9f6888b751aa058cd70627a772db4fa49c86062'
}
root=Path('build/previous')
root.mkdir(parents=True,exist_ok=True)
for kind in sys.argv[1:]:
    digest=sums[kind]
    name='nospoil-cli_0.6.0_amd64.deb' if kind=='debian' else f'NoSpoil-{kind}-0.6.0.zip'
    with urlopen('https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/'+name,timeout=40) as r:
        data=r.read(2_000_000)
    if sha256(data).hexdigest()!=digest:raise ValueError('previous release digest')
    with (root/name).open('xb') as out:out.write(data)
    print('Verified',name,digest)
