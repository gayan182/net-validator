import yaml
import os
from pprint import pprint



with open("data/actual_state.yaml", "r") as f:
    actual_data = yaml.safe_load(f)

with open("data/intended_sot.yaml", "r") as f:
    intended_data = yaml.safe_load(f)

def validate_bgp(intended: dict, actual: dict) -> list:
    intended_devices = intended["devices"]
    actual_devices = actual["devices"]
    difference = []

    for intended_device, intended_bgp in intended_devices.items():
        for actual_device, actual_bgp in actual_devices.items():
            if intended_device == actual_device:
                if intended_bgp['bgp']['asn'] == actual_bgp['bgp']['asn']:
                    print("Local As check passed AS - ", intended_bgp['bgp']['asn'])
                else:
                    difference.append({
                        "local_as": {
                            "intended": intended_bgp['bgp']['asn'],
                            "actual": actual_bgp['bgp']['asn']
                        }
                    })
                
                if intended_bgp['bgp']['router_id'] == actual_bgp['bgp']['router_id']:
                    print("Local As check passed Router ID - ", intended_bgp['bgp']['router_id'])
                else:
                    difference.append({
                        "router_id": {
                            "intended": intended_bgp['bgp']['router_id'],
                            "actual": actual_bgp['bgp']['router_id']
                        }
                    })
                
                if intended_bgp['bgp']['vrf'] == actual_bgp['bgp']['vrf']:
                    print("Local As check passed VRF - ", intended_bgp['bgp']['vrf'])
                else:
                    difference.append({
                        "vrf": {
                            "intended": intended_bgp['bgp']['vrf'],
                            "actual": actual_bgp['bgp']['vrf']
                        }
                    })
                
                for neighbor in intended_bgp['bgp']['neighbors']:
                    for actual_neighbor in actual_bgp['bgp']['neighbors']:
                        if neighbor['ip'] == actual_neighbor['ip']:
                            if neighbor['state'] == actual_neighbor['state']:
                                print("Local As check passed Neighbor State - ", neighbor['state'])
                            else:
                                difference.append({
                                    "neighbors": {
                                        "neighbor_ip": neighbor['ip'],
                                        "intended_state": neighbor['state'],
                                        "actual_state": actual_neighbor['state']
                                    }
                                })
                            if neighbor['send_community'] == actual_neighbor['send_community']:
                                print("Local As check passed Neighbor State - ", neighbor['send_community'])
                            else:
                                difference.append({
                                    "neighbors": {
                                        "neighbor_ip": neighbor['ip'],
                                        "intended_community": neighbor['send_community'],
                                        "actual_community": actual_neighbor['send_community']
                                    }
                                }) 
             
              
    return difference
   
def main():
    pprint(validate_bgp(intended_data, actual_data))

    pprint(intended_data)

if __name__ == "__main__":
    main()  
