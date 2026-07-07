import os
import shutil
import subprocess
import tempfile
import time
from mininet.net import Mininet
from mininet.topo import SingleSwitchTopo
from mininet.node import OVSBridge
from mininet.log import setLogLevel

def run():
    n = int(os.environ.get("N", 100))
    with tempfile.TemporaryDirectory() as run_dir:
        os.environ["OVS_RUNDIR"] = run_dir
        db = f"{run_dir}/conf.db"
        sock = f"{run_dir}/db.sock"
        ovs_prefix = os.path.dirname(os.path.dirname(shutil.which("ovsdb-tool")))
        schema = os.path.join(ovs_prefix, "share", "openvswitch", "vswitch.ovsschema")
        subprocess.run(["ovsdb-tool", "create", db, schema], check=True, capture_output=True)
        ovsdb = subprocess.Popen(["ovsdb-server", db, f"--remote=punix:{sock}",
                                   "--remote=db:Open_vSwitch,Open_vSwitch,manager_options"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.5)
        vswitchd = None
        try:
            subprocess.run(["ovs-vsctl", f"--db=unix:{sock}", "--no-wait", "init"], check=True, capture_output=True)
            vswitchd = subprocess.Popen(["ovs-vswitchd", f"unix:{sock}", "--no-chdir"],
                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            net = Mininet(topo=SingleSwitchTopo(n), switch=OVSBridge, controller=None)
            net.start()
            net.stop()
        finally:
            if vswitchd:
                vswitchd.terminate(); vswitchd.wait()
            ovsdb.terminate(); ovsdb.wait()


if __name__ == "__main__":
    setLogLevel("warning")
    run()
