import yaml
from pprint import pprint



with open("data/actual_state.yaml", "r") as f:
    actual_data = yaml.safe_load(f)

with open("data/intended_sot.yaml", "r") as f:
    intended_data = yaml.safe_load(f)

def validate_ospf(intended: dict, actual: dict) -> list:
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

    def get_ospf_config(device):
        if not device:
            return None
        if "ospf" in device:
            return device["ospf"]
        if "bgp" in device and "ospf" in device["bgp"]:
            return device["bgp"]["ospf"]
        return None

    for intended_device_name, intended_device in intended_devices.items():
        
        actual_device = actual_devices.get(intended_device_name)

        if not actual_device:
            difference.append({
                "device" : intended_device_name,
                "field" : "ospf",
                "intended" : "present",
                "actual" : "missing",
            })
            continue

        intended_ospf = get_ospf_config(intended_device)
        actual_ospf = get_ospf_config(actual_device)

        if not intended_ospf or not actual_ospf:
            difference.append({
                "device" : intended_device_name,
                "field" : "ospf",
                "intended" : "present" if intended_ospf else "missing",
                "actual" : "present" if actual_ospf else "missing",
            })
            continue

        compare_field(difference,intended_device_name,"ospf.process_id",intended_ospf.get('process_id'),actual_ospf.get('process_id'))
        compare_field(difference,intended_device_name,"ospf.router_id",intended_ospf.get('router_id'),actual_ospf.get('router_id'))
        
        actual_neighbor_by_id = {}
        for neighbor in actual_ospf.get("neighbors", []):
            neighbor_id = neighbor.get("neighbor_id") or neighbor.get("ip")
            actual_neighbor_by_id[neighbor_id] = neighbor
        
        actual_interface_by_name = {}
        for interface in actual_ospf.get("interfaces", []):
            interface_name = interface.get("name") or interface.get("interface")
            actual_interface_by_name[interface_name] = interface

        for intended_neighbor in intended_ospf.get("neighbors", []):
            intended_neighbor_id = intended_neighbor.get("neighbor_id") or intended_neighbor.get("ip")
            actual_neighbor = actual_neighbor_by_id.get(intended_neighbor_id)
            if not actual_neighbor:
                difference.append({
                    "device" : intended_device_name,
                    "field" : "ospf.neighbors",
                    "intended" : intended_neighbor,
                    "actual" : "missing",
                })
                continue

            compare_field(difference,intended_device_name,f"ospf.neighbors.{intended_neighbor_id}.interface",intended_neighbor.get('interface'),actual_neighbor.get('interface'))
            compare_field(difference,intended_device_name,f"ospf.neighbors.{intended_neighbor_id}.state",intended_neighbor.get('state'),actual_neighbor.get('state'))

        for intended_interface in intended_ospf.get("interfaces", []):
            intended_interface_name = intended_interface.get("name") or intended_interface.get("interface")
            actual_interface = actual_interface_by_name.get(intended_interface_name)
            if not actual_interface:
                difference.append({
                    "device" : intended_device_name,
                    "field" : "ospf.interfaces",
                    "intended" : intended_interface,
                    "actual" : "missing",
                })
                continue

            interface_field = f"ospf.interfaces.{intended_interface_name}"
            compare_field(difference,intended_device_name,f"{interface_field}.area",intended_interface.get('area'),actual_interface.get('area'))
            compare_field(difference,intended_device_name,f"{interface_field}.cost",intended_interface.get('cost'),actual_interface.get('cost'))
            compare_field(difference,intended_device_name,f"{interface_field}.network_type",intended_interface.get('network_type'),actual_interface.get('network_type'))
            compare_field(difference,intended_device_name,f"{interface_field}.hello_interval",intended_interface.get('hello_interval'),actual_interface.get('hello_interval'))
            compare_field(difference,intended_device_name,f"{interface_field}.dead_interval",intended_interface.get('dead_interval'),actual_interface.get('dead_interval'))


    return difference
   
def main():
    pprint(validate_ospf(intended_data, actual_data))

if __name__ == "__main__":
    main()  
