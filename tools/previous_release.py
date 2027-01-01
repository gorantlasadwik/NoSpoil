"""Stage only hash-verified public files for upgrade trials."""
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256
import sys

sums={
 'desktop':'00363a44bfec9f6d1b3995894021cdcccac4d4105cb329ae19864a0739ea4971',
 'extension':'0306d2b9a9ef9bba4c5a53706c2de6c4501d8b7456079e63aeb824701a9a24e8',
 'jobs081':'99bbec47e837acc1da8eaff45e8f6873ab7b443f08fb74924d0b58b537cb77f8',
 'jobs':'80dcd46cd1a267db2047f124447220fcecef59f9f51b28de043cc3ec069b4d34',
 'companion':'4dd91ca974bf9f7544b39002b7b74a791cd350fefbf57a48088ab9624c9a5bc3',
 'debian':'ab37041783957d70143a7507009495f93367acd139bc99fb9dbe67b70b3baac6'
}
root=Path('build/previous')
root.mkdir(parents=True,exist_ok=True)
for kind in sys.argv[1:]:
    digest=sums[kind]
    version='0.8.1' if kind=='jobs081' else '0.8.0'
    if kind=='jobs081':kind='jobs'
    name='nospoil-cli_0.8.0_amd64.deb' if kind=='debian' else f'NoSpoil-{kind}-{version}.zip'
    with urlopen(f'https://github.com/gorantlasadwik/NoSpoil/releases/download/v{version}/'+name,timeout=40) as r:
        data=r.read(2_000_000)
    if sha256(data).hexdigest()!=digest:raise ValueError('previous release digest')
    with (root/name).open('xb') as out:out.write(data)
    print('Verified',name,digest)
