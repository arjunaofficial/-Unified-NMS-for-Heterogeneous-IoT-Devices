from pysnmp.hlapi import *
import time
import random

def start_agent():
    print("SNMP Agent running (simulating CPU load)...")
    while True:
        cpu = random.randint(10, 90)
        print(f"Device CPU Load: {cpu}%")
        time.sleep(2)

if __name__ == "__main__":
    start_agent()
