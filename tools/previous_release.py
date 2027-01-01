"""Stage only hash-verified public 0.7.0 files for upgrade trials."""
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256
import sys

sums={
 'desktop':'6145f2823848bfd01b1be4e71c61cd16c24cc4abb5a81ef18181fca5589824db',
 'extension':'3e065eb1c27ba03fb2c3cb67a2c51f608e7ea178c4d6646a8fefa0dbb0b69e0b',
 'jobs':'35eab9ab670899a8e76ad445acb8043c4d5db5d76b47ee953a99f75afc4762d1',
 'companion':'5db6569ae1959dc73e5de6182300cfef66d1e048d866d9a907dab71196eeca24',
 'debian':'464070cd85da78665c8680e4ed052f01db8abed007043cc4eb03c377c8d8707b'
}
root=Path('build/previous')
root.mkdir(parents=True,exist_ok=True)
for kind in sys.argv[1:]:
    digest=sums[kind]
    name='nospoil-cli_0.7.0_amd64.deb' if kind=='debian' else f'NoSpoil-{kind}-0.7.0.zip'
    with urlopen('https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.7.0/'+name,timeout=40) as r:
        data=r.read(2_000_000)
    if sha256(data).hexdigest()!=digest:raise ValueError('previous release digest')
    with (root/name).open('xb') as out:out.write(data)
    print('Verified',name,digest)
