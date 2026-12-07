#!/usr/bin/env python3
"""
7COM2008 Wireless, Mobile and Cloud Networking - Coursework TASK 3
Student ID : 25114579

Cloud access (Figure 3 of the brief):
    H1 --\
          s1 ---- s2 ---- s3 ---- nat0 ---- Internet ---- render.com
    H2 --/
  * 3 switches in a line, 2 hosts on s1
  * nat0 is a Mininet NAT node in the root namespace: it masquerades the
    10.0.0.0/24 Mininet subnet behind the VM's own internet connection
  * H1 and H2 use nat0 (10.0.0.254) as their default gateway
  * Public DNS (8.8.8.8 / 8.8.4.4) is written to /etc/resolv.conf so the
    hosts can resolve *.onrender.com (the original file is restored on exit)

Run:   sudo python3 task3_cloud.py
Then:  xterm h1   ->   curl https://<your-site>.onrender.com
                       w3m  https://<your-site>.onrender.com   (or lynx)
Clean: sudo mn -c
"""

import os
import shutil

from mininet.net import Mininet
from mininet.node import OVSKernelSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info

RESOLV = '/etc/resolv.conf'
RESOLV_BACKUP = '/tmp/resolv.conf.task3.bak'
# Replace with the URL Render gives you after deploying your site
SITE_URL = 'https://cloudpage-25114579.onrender.com'


def set_public_dns():
    "Mininet hosts share the VM's file system, so they share resolv.conf."
    real = os.path.realpath(RESOLV)
    shutil.copy(real, RESOLV_BACKUP)
    with open(RESOLV, 'w') as f:
        f.write('nameserver 8.8.8.8\nnameserver 8.8.4.4\n')


def restore_dns():
    if os.path.exists(RESOLV_BACKUP):
        shutil.copy(RESOLV_BACKUP, os.path.realpath(RESOLV))


def cloud():
    "Build the 3-switch / 2-host topology with NAT to the internet."
    # No SDN controller needed: switches run as standalone learning switches.
    net = Mininet(controller=None, switch=OVSKernelSwitch,
                  ipBase='10.0.0.0/24')

    info('*** Adding switches\n')
    s1 = net.addSwitch('s1', failMode='standalone')
    s2 = net.addSwitch('s2', failMode='standalone')
    s3 = net.addSwitch('s3', failMode='standalone')

    info('*** Adding hosts\n')
    # defaultRoute is applied after the IP address is configured
    h1 = net.addHost('h1', ip='10.0.0.1/24', mac='00:00:00:00:00:01',
                     defaultRoute='via 10.0.0.254')
    h2 = net.addHost('h2', ip='10.0.0.2/24', mac='00:00:00:00:00:02',
                     defaultRoute='via 10.0.0.254')

    info('*** Adding links (H1,H2 - s1 - s2 - s3)\n')
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(s1, s2)
    net.addLink(s2, s3)

    info('*** Adding NAT gateway on s3 (the "cloud" side)\n')
    # nat0 is linked to s3; it enables IP forwarding and an iptables
    # MASQUERADE rule so 10.0.0.0/24 can reach the internet via the VM
    net.addNAT(name='nat0', connect=s3, ip='10.0.0.254/24')

    info('*** Setting public DNS for the hosts\n')
    set_public_dns()

    try:
        info('*** Starting network\n')
        net.start()
        # make sure both hosts point at the NAT gateway
        for h in (h1, h2):
            h.setDefaultRoute('via 10.0.0.254')

        info('\n*** Quick checks (see README):\n')
        info('    pingall\n')
        info('    h1 ip route                 # default via 10.0.0.254\n')
        info('    h1 ping -c 3 8.8.8.8        # internet by IP\n')
        info('    h1 ping -c 3 google.com     # internet by name (DNS)\n')
        info('    xterm h1  then:  curl %s\n' % SITE_URL)
        info('                     w3m  %s\n' % SITE_URL)

        CLI(net)
    finally:
        info('*** Stopping network and restoring DNS\n')
        net.stop()
        restore_dns()


if __name__ == '__main__':
    setLogLevel('info')
    cloud()
