"""Private QNX-to-KI traffic in the emulated network."""
RULES=b"""pass out quick on tun0 inet proto udp from 160.48.199.119 to 239.192.255.0/24 port { 30490,30491 }
pass in quick on tun0 inet proto udp from 160.48.199.96 to 239.192.255.0/24 port { 30490,30491 }
pass out quick on tun0 inet proto udp from 160.48.199.119 to 160.48.199.96 port { 30490,30491,30501,30502,30503,30504,30599 } keep state
pass in quick on tun0 inet proto udp from 160.48.199.96 to 160.48.199.119 port { 30490,30491,30501,30567,30568 } keep state
pass out quick on tun0 inet proto tcp from 160.48.199.119 to 160.48.199.96 port { 30501,30502,30503,30504 } flags S/SA keep state
pass in quick on tun0 inet proto tcp from 160.48.199.96 to 160.48.199.119 port 30501 flags S/SA keep state
"""
START=b"""if [ -f /dev/shmem/ki6.ready ] && [ -s /etc/pf.conf ]; then
  ( cat /etc/pf.conf && echo && cat /fs/shim/ki6.conf ) > /dev/shmem/ki6-pf && /bin/pfctl -nf /dev/shmem/ki6-pf && /bin/pfctl -f /dev/shmem/ki6-pf && echo up > /dev/shmem/ki6.net
fi
"""
