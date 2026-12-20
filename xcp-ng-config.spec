Name:           xcp-ng-config
Version:        0
Release:        2.3%{?dist}

Summary:        XCP-ng configuration files
Group:          System Environment/Base
License:        GPL-2.0-or-later
URL:            https://github.com/xcp-ng-rpms/xcp-ng-config

Obsoletes:      xcp-ng-release < 8.99.0-0.8.ydi.17

%description
XCP-ng configuration files

%install
# mask stunnel.service, we use only stunnel@xapi.service
install -d -m755 %{buildroot}%{_sysconfdir}/systemd/system
ln -s /dev/null %{buildroot}%{_sysconfdir}/systemd/system/stunnel.service

# mask sshd.socket, we use only sshd.service: having both enabled makes them
# conflict, which prevents ssh from being reliably available at boot when
# configured in xapi
ln -s /dev/null %{buildroot}%{_sysconfdir}/systemd/system/sshd.socket

# enable persistent systemd journal
install -d -m755 %{buildroot}/var/log/journal

# journald config overrides
install -d -m755 %{buildroot}%{_prefix}/lib/systemd/journald.conf.d
cat > %{buildroot}%{_prefix}/lib/systemd/journald.conf.d/00-xcpng.conf <<'EOF'
[Journal]
# allow use of 3G of the 3.3G log filesystem (default was 10%)
SystemMaxUse=3G
EOF
# place for users to set their own overrides
install -d -m755 %{buildroot}%{_sysconfdir}/systemd/journald.conf.d
cat > %{buildroot}%{_sysconfdir}/systemd/journald.conf.d/90-custom.conf <<'EOF'
# This file is reserved for user customisation, preserved on upgrade
EOF

# Add xcp-ng repo.  The [repo-id] has to match XAPI updater.py plugin.
install -d -m 755 %{buildroot}%{_sysconfdir}/yum.repos.d
%ifarch riscv64
# riscv64: there is no riscv64 tree on updates.xcp-ng.org. Point at the
# experimental rounds of gounthar/xcpng-riscv64-rpms, whose metadata GitHub
# Pages serves (gounthar/xcpng-riscv64-stack#376). The rounds are signed,
# RPMs and repomd.xml both, with the key shipped below (#381).
cat > %{buildroot}%{_sysconfdir}/yum.repos.d/xcp-ng.repo <<'EOF'
# This file will be overwritten on upgrade, do not modify
[xcp-ng-base]
name=XCP-ng 9 proto (riscv64, experimental)
baseurl=https://gounthar.github.io/xcpng-riscv64-rpms/latest/
%else
cat > %{buildroot}%{_sysconfdir}/yum.repos.d/xcp-ng.repo <<'EOF'
# This file will be overwritten on upgrade, do not modify
[xcp-ng-base]
name=XCP-ng 9 proto
baseurl=https://updates.xcp-ng.org/9/9.0/incoming/x86_64_v2/
%endif
priority=1
failovermethod=priority
skip_if_unavailable=False
%ifarch riscv64
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-xcpng-riscv64
gpgcheck=1
repo_gpgcheck=1
%else
# nothing signed yet
#gpgkey=https://xcp-ng.org/RPM-GPG-KEY-xcpng
gpgcheck=0
%endif
EOF

# Permit ssh root login
install -d -m 700 %{buildroot}%{_sysconfdir}/ssh/sshd_config.d
# "30" sorts before Alma 10.0's "40" and leaves room for overriding
cat > %{buildroot}%{_sysconfdir}/ssh/sshd_config.d/30-xcpng.conf <<'EOF'
# This file will be overwritten on upgrade, do not modify
PermitRootLogin yes
EOF
cat > %{buildroot}%{_sysconfdir}/ssh/sshd_config.d/00-custom.conf <<'EOF'
# This file is reserved for user customisation, preserved on upgrade
EOF

# Distro key for RPM signature verification
install -d -m 755 %{buildroot}%{_sysconfdir}/pki/rpm-gpg
cat > %{buildroot}%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-xcpng9 <<'EOF'
-----BEGIN PGP PUBLIC KEY BLOCK-----
Version: GnuPG v1

mQINBGruDxYBEACpHyGFugkR1Jqj9SAKeD5zCmX/yV+pI7eMM7UG59XZkx/4V1/p
HKrgsF4fBiH93sNjHhWoWKK9RPfMAlvBTRjO59s5Rl4El59WD9zPTdUxJeJDQLks
flXQjAyq9FtnErFK+jRT1i/b7bLsFuKzsz4Pskx3uSUCYxCf2ceUv0K0/NSJ9z3R
59VXI+4GlzgCSCwiggD5hpLNtF092nrnxUorVLqFPrBy+rP/aIXQ3Bjs/dzUz46j
GJPYX1vni6AxkADCvP4GSe2YgkKBvPc3nhcqjn1mnlr/EDVnuydqwFQjnr5lPjUM
bRbDXvqXaE4AaNc2m/q+SngQF478/JEh/hMt10/SLmvnvQf91JyiumlXpMcG9777
Tp2YoZp4OSAqY6Hm8CBWS2mTVKDdKwuAmBSx5XUMn85fuf9XgSh0BYvwPk3tCZ32
q5H5+YqGgVwWo+jT+gy8bRBLR8zOKfv6fll9bK1RH7FJHUdvsp6dIJqLeqsllONo
zFgR4ysOlGlT/mSsFokSHiOlOygH7bTXoiBzD0qgoRucrsbrxaUxKeZfiT+aUyfL
j3Vs8IDdlSXKuEwwllT/LeUXdwXyj6QCrCks/4wp9zBKNCraEeS9wh+XT2C6koyw
udZKIVn3msua40SLpr+orr1693CPO3JylLvYk3nzZIHh2VB7HUfLzvXPdwARAQAB
tEJYQ1AtbmcgOSBLZXkgKFhDUC1uZyA5IE9mZmljaWFsIFNpZ25pbmcgS2V5KSA8
c2VjdXJpdHlAeGNwLW5nLm9yZz6JAjgEEwEIACIFAmruDxYCGwMGCwkIBwMCBhUI
AgkKCwQWAgMBAh4BAheAAAoJEOX2E7m1AZb8CtwP/1KDzY7m/cL678BPkLlnf7S3
KrRBGv17KNX6CKH+l1hBkOazmFCfZFi5/zlIQYgRYuMuTxKeVuYAjqywd+oNS3Ot
j7ruUrT4y4pNgJMFxAUwfz6cKqezdhmXHKfNXKxedIDknhDOWgLf/6ZmCr3w0Ddp
Z/paFTZ1a9Y1bqiGH2hr0Z72EY2pAW0Wpjt3EXPFyqurhtpVKiZoRMX4pe72sA9x
cPNW7jsi4kf4U3Qb/s0AMVA8DVU+EiVOo0NTXlA1KVJiRpL0plngLy+O/Ho/9UTn
fW7VWAJGCsEfL0w3uHxbCfSGzGiGFPirAqovl6pzchdcuHqTZbZG0Z/mbXDO9QM1
vvDI2W7jdN/DbA5a4SqkyTAN9W9NkJrE/cdQ9zSvVPO6OI8r96z2bZ3P9aAp33IL
fq/5oioP+A5h1whIyuLwWRdJTA2/VqzbagCtkTnN2H0bIUZG379xQq8P/Z4nusOw
3yVR9J/vyw7W58YiRIusSsJaFFoZrjIfEoyeYrXnsa2I4E6/zX1i1CzDrs+52O6o
pst5Df3X1HOEHy0wIsjwZxH+oa41HchCNRy0phy5jJZf7nQyynhMOCPxoiKaagnU
WXkBeeAt8tYCd3Yo8OJfoLsRxKhEUhxD/Oc6WKWSJyLK4hG0wRppeeuk0ORs101w
7aLywW75OquORc0lJ4+z
=WlOg
-----END PGP PUBLIC KEY BLOCK-----
EOF
%ifarch riscv64
# repo_gpgcheck makes dnf ask before it trusts the rounds key, and the
# makecache timer has nobody to answer, so on a fresh host it fails until
# someone runs dnf with -y (gounthar/xcpng-riscv64-stack#404). Answer it
# for xcp-ng-base only, whose key this package ships, before the unit's
# own makecache, which keeps prompting (and failing) for any other repo.
# makecache installs nothing; dnf keeps the trusted key through clean all.
install -d -m755 %{buildroot}%{_prefix}/lib/systemd/system/dnf-makecache.service.d
cat > %{buildroot}%{_prefix}/lib/systemd/system/dnf-makecache.service.d/10-xcpng-riscv64-key.conf <<'EOF'
[Service]
ExecStartPre=-/usr/bin/dnf -q -y makecache --repo xcp-ng-base
EOF
%endif

%ifarch riscv64
# Signing key of the riscv64 rounds (gounthar/xcpng-riscv64-stack#381)
cat > %{buildroot}%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-xcpng-riscv64 <<'EOF'
-----BEGIN PGP PUBLIC KEY BLOCK-----

mQINBGsgIP0BEADTfXF6FWvA1UVCkJKdablgJdkBsNqg8nanmKbunxGpy3Pw2OGX
1VAuKqNci1HqRtaojNaSGlo+WMeN2xzgw50rUZqC0NXVMwIy/J3wQrZUEh2gZMoA
Gnd/dczCkvJaMpkYYJdCwFXOhzC8wb/42k3kDwPXgvbGOTZa0CF5ULzrCElGjG6k
4Vw9BUOmeA3yaQlx7cGznvfirbzzRM0BF3k+7tGnCZJdAUepYpc82FdFHPPvax30
cszHhaA9Bq5pSYQHO7EMbzOGipw3KhWweBs9iEmesIK/M7Z40gULo7VoDhlsQwp8
tjG81Iv1gbUWkGsgx2NeBQ0DKbF6G6Lzk9V09sXgiQBu8k1HO9/wrkDq2UjP2bqd
Nh8SNUrL2v7S71b3K0l6wAckw1+XwTg3HDl4ZMKWiqynj4Rj4dNOGkG/rJM4CWly
OZhYxVSKa2QqC+L0Mz6y9SDXpdL24jKWAYNdFLUjauKeRnpe7eLXMl5xqdRn2xk2
4NucmRRwmeqx3hQoKuFSO57DdDsRmqBmVlkfaWEMGmvRhQoAN4BG4R3O/KPtqPeO
X+WKOtxspzNkt02h6X/tzDzUKOE+L/ey+BmBfvpv63xk86GWhV7NZXmpKseRRYBr
9A9bqe+P4y26OZTFh1XOP8xy/+/BYCI1og6rkJ8hE3ts062b6lHqyHKKIQARAQAB
tFdYQ1AtbmcgcmlzY3Y2NCBleHBlcmltZW50YWwgcm91bmRzIDIgKGdvdW50aGFy
L3hjcG5nLXJpc2N2NjQtcnBtcykgPGdvdW50aGFyQGdtYWlsLmNvbT6JAlQEEwEK
AD4WIQS3baHz0OFYRqLyzqtfYj2eutiRUQUCayAg/QIbAwUJA8JnAAULCQgHAgYV
CgkICwIEFgIDAQIeAQIXgAAKCRBfYj2eutiRUXOND/90osIs6RnAfFP4LuiQ3YCh
vdx/GTq2Wcpgb4mTIJMDI3NS0xpTjE93767L2czuqnTdj2EXF8c332IjWBDEeKCw
YMWGgtVuGfx78yUeq2AHz5yl0GDC/0fMGH8z0B4ZgtTrEOaLg4PxFJQ2afp7D99d
K3lF+WbAEj3nFoAsP15WT5H9Zq1q5/FSzFunMN4lv2xMzJwn2AIvWWW+WaKa0738
vn3uX33OU1I+06aMeKLVLA1LZUGo96nf/x6e9hfFYqMJxJDuj80QOydmwwiNeKHA
RwHj5MwqhJ1Jjsw/3ab56Lc3F7hz0EWvEPuNtZEk8W+ocwk6yDk1soucAS9ZNRYc
zkuZ3qVrb8A2hqwswEPvsAG20HQJaq558CrvpxMcw7YHwkByGq7YF2nnMe6ZLjr/
UXob9bEQW5KzL1jVXr7PWUYHsKJKk7AGyaK+1uD7I85zp4C0eC8+UnuFVIn92uaR
Nzc8LDGaCZ/SAj7Hmp9Eqqi4NWl04vZbSpNGCc8oSKLuSeju9q4m7dtP1UYdgerw
4YN9mpaaBQqigygQtgffCXF3HWrJK8YdkLibPogpIQyIKDYQUJwSyq8B5g/1rvdS
sHQ6jjA2g9b9zkUuRXkNZF2q00K322z78sYHEgQzu9rVQxSzBWasgKZyx33myADl
ld+UJpnKUMYC4Zf56Ys/wg==
=TQEQ
-----END PGP PUBLIC KEY BLOCK-----
EOF
%endif

%files
%config(noreplace) %{_sysconfdir}/ssh/sshd_config.d/00-custom.conf
%config %{_sysconfdir}/ssh/sshd_config.d/30-xcpng.conf
%config(noreplace) %{_sysconfdir}/systemd/journald.conf.d/90-custom.conf
%{_sysconfdir}/systemd/system/sshd.socket
%{_sysconfdir}/systemd/system/stunnel.service
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-xcpng9
%ifarch riscv64
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-xcpng-riscv64
%endif
%{_sysconfdir}/yum.repos.d/
%{_prefix}/lib/systemd/
/var/log/journal/

%changelog
* Sun Dec 20 2026 Bruno Verachten <gounthar@gmail.com> - 0-2.3
- riscv64: let dnf-makecache trust the rounds key without a prompt
  (gounthar/xcpng-riscv64-stack#404)

* Mon Dec 14 2026 Bruno Verachten <gounthar@gmail.com> - 0-2.2
- riscv64: check signatures on the rounds repo (gpgcheck, repo_gpgcheck)
  and ship its signing key

* Sun Dec 13 2026 Bruno Verachten <gounthar@gmail.com> - 0-2.1
- riscv64: point xcp-ng.repo at the gounthar/xcpng-riscv64-rpms rounds

* Fri Nov 27 2026 Yann Dirson <yann.dirson@vates.tech> - 0-2
- mask stunnel.service
- mask sshd.socket

* Mon Nov 09 2026 Yann Dirson <yann.dirson@vates.tech> - 0-1
- Initial release
- Enable persistent systemd journal with suitably large size, enable user overrides
- Ship xcp-ng.repo, previously in xcp-ng-release
- Permit ssh root login
- Include GPG key for XCP-ng 9
