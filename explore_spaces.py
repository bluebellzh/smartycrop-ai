#!/usr/bin/env python3
"""
Explore available virtual try-on spaces
"""
from gradio_client import Client
import json

def explore_space(space_name):
    """Explore a space to understand its API"""
    try:
        print(f"\n🔍 Exploring: {space_name}")
        client = Client(space_name)
        
        # Get view info
        view_info = client.view_api(all_endpoints=True)
        print(f"📋 API Info for {space_name}:")
        print(view_info)
        
        return True
    except Exception as e:
        print(f"❌ Failed to explore {space_name}: {e}")
        return False

def main():
    """Explore available spaces"""
    spaces = [
        "yisol/IDM-VTON",
        "Kwai-Kolors/Kolors-Virtual-Try-On",
        "multimodalart/virtual-try-on",
        "levihsu/OOTDiffusion",
        "geekyrakshit/virtual-try-on"
    ]
    
    print("🔍 Exploring Virtual Try-On Spaces")
    print("=" * 50)
    
    for space in spaces:
        explore_space(space)

if __name__ == "__main__":
    main()