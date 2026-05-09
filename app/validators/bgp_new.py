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
    def compare_field(results, device, field, intended_value, actual_value):
        if intended_value != actual_value:
            results.append({
                "device" : device,
                "field" : field,
                "intended" : intended_value,
                "actual" : actual_value,
            })

    for intended_device_name, intended_device in intended_devices.items():
        
        actual_device = actual_devices.get(intended_device_name)

        if not actual_device:
            difference.append({
                "device" : intended_device_name,
                "field" : "bgp",
                "intended" : "present",
                "actual" : "missing",
            })
            continue
        intended_bgp= intended_device["bgp"]
        actual_bgp= actual_device["bgp"]

        compare_field(difference,intended_device_name,"bgp.asn",intended_bgp.get('asn'),actual_bgp.get('asn'))
        compare_field(difference,intended_device_name,"bgp.router-id",intended_bgp.get('router_id'),actual_bgp.get('router_id'))
        compare_field(difference,intended_device_name,"bgp.vrf",intended_bgp.get('vrf'),actual_bgp.get('vrf'))
        #print(intended_device["bgp"]["neighbors"])

        actual_neighbor_by_ip = {}
        for neighbor in actual_bgp.get("neighbors", []):
            actual_neighbor_by_ip[neighbor["ip"]] = neighbor
            
        
        for intended_neighbor in intended_bgp.get("neighbors", []):
            actual_neighbor = actual_neighbor_by_ip.get(intended_neighbor["ip"])
            if not actual_neighbor:
                difference.append({
                    "device" : intended_device_name,
                    "field" : "bgp.neighbors",
                    "intended" : intended_neighbor,
                    "actual" : "missing",
                })
                continue

            compare_field(difference,intended_device_name,f"bgp.{actual_neighbor['ip']}.state",intended_neighbor.get('state'),actual_neighbor.get('state'))
            compare_field(difference,intended_device_name,f"bgp.{actual_neighbor['ip']}.send-community",intended_neighbor.get('send_community'),actual_neighbor.get('send_community'))
            compare_field(difference,intended_device_name,f"bgp.{actual_neighbor['ip']}.remote-asn",intended_neighbor.get('remote_asn'),actual_neighbor.get('remote_asn'))
            compare_field(difference,intended_device_name,f"bgp.{actual_neighbor['ip']}.update-source",intended_neighbor.get('update_source'),actual_neighbor.get('update_source'))
              
    return difference
   
def main():
    pprint(validate_bgp(intended_data, actual_data))

    pprint(intended_data)

if __name__ == "__main__":
    main()  