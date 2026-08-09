"""gem5 SE-mode configuration for Assignment 6 TLP DAXPY experiments.
Use with a compiled pthread DAXPY binary and MinorCPU.
Example:
  build/X86/gem5.opt gem5_tlp_minor_config.py --binary ./daxpy_pthreads --threads 4
"""
import argparse
import m5
from m5.objects import *

parser = argparse.ArgumentParser()
parser.add_argument("--binary", required=True)
parser.add_argument("--threads", type=int, default=4)
parser.add_argument("--size", type=int, default=1000000)
args = parser.parse_args()

system = System()
system.clk_domain = SrcClockDomain(clock="1GHz", voltage_domain=VoltageDomain())
system.mem_mode = "timing"
system.mem_ranges = [AddrRange("512MB")]
system.cpu = [MinorCPU(cpu_id=i) for i in range(args.threads)]

system.membus = SystemXBar()
system.system_port = system.membus.cpu_side_ports

for cpu in system.cpu:
    cpu.createInterruptController()
    cpu.icache_port = system.membus.cpu_side_ports
    cpu.dcache_port = system.membus.cpu_side_ports

system.mem_ctrl = MemCtrl()
system.mem_ctrl.dram = DDR3_1600_8x8(range=system.mem_ranges[0])
system.mem_ctrl.port = system.membus.mem_side_ports

process = Process()
process.cmd = [args.binary, str(args.threads), str(args.size)]
for cpu in system.cpu:
    cpu.workload = process
    cpu.createThreads()

root = Root(full_system=False, system=system)
m5.instantiate()
print("Beginning gem5 TLP DAXPY simulation")
exit_event = m5.simulate()
print("Exiting @ tick {} because {}".format(m5.curTick(), exit_event.getCause()))
