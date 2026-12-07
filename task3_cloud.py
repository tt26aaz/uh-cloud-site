#!/usr/bin/env python3
"""Task 3 two-host emulation with outbound NAT through the Ubuntu VM."""

from mininet.cli import CLI
from mininet.log import setLogLevel
from mininet.net import Mininet


def run():
    net = Mininet(controller=None, ipBase="10.73.0.0/24", build=False)
    try:
        s1 = net.addSwitch("s1", failMode="standalone")
        s2 = net.addSwitch("s2", failMode="standalone")
        s3 = net.addSwitch("s3", failMode="standalone")
        h1 = net.addHost("h1", ip="10.73.0.1/24", defaultRoute="via 10.73.0.254")
        h2 = net.addHost("h2", ip="10.73.0.2/24", defaultRoute="via 10.73.0.254")
        net.addLink(h1, s1)
        net.addLink(s1, s2)
        net.addLink(s2, s3)
        net.addLink(s3, h2)
        net.addNAT(
            name="nat0", connect=s3, ip="10.73.0.254/24",
        )
        net.start()
        CLI(net)
    finally:
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    run()
