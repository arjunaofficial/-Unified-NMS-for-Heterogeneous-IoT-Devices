import time
import random

def read_snmp_value():
    print("SNMP Manager started...")
    while True:
        cpu = random.randint(10, 90)
        print(f"SNMP Manager Read CPU Load: {cpu}%")
        time.sleep(2)

if __name__ == "__main__":
    read_snmp_value()
