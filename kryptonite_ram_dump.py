#!/usr/bin/env python3
"""
Kryptonite RAM Dump Tool
A Python script for automated RAM memory acquisition for forensic analysis.
Supports Windows, Kali Linux, and Parrot OS.
"""

import os
import sys
import platform
import subprocess
import hashlib
import time
import datetime
import shutil
from pathlib import Path


class KryptoniteRamDump:
    def __init__(self):
        self.current_directory = os.getcwd()
        self.timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self.md5_hash = self.generate_md5()
        self.output_directory = f"{self.timestamp}_{self.md5_hash}"
        
    def generate_md5(self):
        """Generate MD5 hash based on current timestamp and system info."""
        data = f"{self.timestamp}_{platform.system()}_{platform.machine()}"
        return hashlib.md5(data.encode()).hexdigest()[:8]
    
    def detect_os(self):
        """Detect the operating system and return appropriate configuration."""
        system = platform.system().lower()
        if system == "windows":
            return "windows"
        elif system == "linux":
            # Try to detect specific Linux distributions
            try:
                with open("/etc/os-release", "r") as f:
                    content = f.read().lower()
                    if "kali" in content:
                        return "kali"
                    elif "parrot" in content:
                        return "parrot"
                    else:
                        return "linux"
            except FileNotFoundError:
                return "linux"
        else:
            return "unknown"
    
    def create_output_directory(self):
        """Create the output directory for RAM dump."""
        try:
            os.makedirs(self.output_directory, exist_ok=True)
            print(f"[+] Created output directory: {self.output_directory}")
            return True
        except Exception as e:
            print(f"[-] Error creating output directory: {e}")
            return False
    
    def windows_ram_dump(self):
        """Perform RAM dump on Windows using winpmem."""
        print("[+] Starting Windows RAM dump...")
        
        winpmem_path = os.path.join(self.current_directory, "winpmem.exe")
        if not os.path.exists(winpmem_path):
            print("[-] winpmem.exe not found in current directory")
            return False
        
        output_file = os.path.join(self.output_directory, f"{self.md5_hash}.mem")
        
        try:
            # Run winpmem to capture RAM
            cmd = [winpmem_path, "-o", output_file, "-dd"]
            print(f"[+] Executing: {' '.join(cmd)}")
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                print(f"[+] RAM dump completed successfully: {output_file}")
                return True
            else:
                print(f"[-] RAM dump failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print("[-] RAM dump timed out")
            return False
        except Exception as e:
            print(f"[-] Error during Windows RAM dump: {e}")
            return False
    
    def linux_ram_dump(self, distro="kali"):
        """Perform RAM dump on Linux using kernel modules."""
        print(f"[+] Starting {distro.capitalize()} Linux RAM dump...")
        
        # Determine kernel module path
        if distro == "kali":
            kernel_module = os.path.join(self.current_directory, "Kali.ko")
        elif distro == "parrot":
            kernel_module = os.path.join(self.current_directory, "Parrot.ko")
        else:
            kernel_module = os.path.join(self.current_directory, "Kali.ko")  # Default to Kali
        
        if not os.path.exists(kernel_module):
            print(f"[-] Kernel module not found: {kernel_module}")
            return False
        
        output_file = os.path.join(self.output_directory, f"{self.md5_hash}.mem")
        
        try:
            # Load kernel module
            load_command = [
                "sudo",
                "insmod",
                kernel_module,
                f"path={output_file}",
                "format=raw"
            ]
            
            print(f"[+] Loading kernel module: {' '.join(load_command)}")
            result = subprocess.run(load_command, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"[-] Failed to load kernel module: {result.stderr}")
                return False
            
            # Wait for memory acquisition
            print("[+] Memory acquisition in progress...")
            time.sleep(10)  # Give time for acquisition
            
            # Unload kernel module
            unload_command = ["sudo", "rmmod", os.path.basename(kernel_module).replace(".ko", "")]
            subprocess.run(unload_command, capture_output=True)
            
            if os.path.exists(output_file) and os.path.getsize(output_file) > 0:
                print(f"[+] RAM dump completed successfully: {output_file}")
                return True
            else:
                print("[-] RAM dump file not found or empty")
                return False
                
        except Exception as e:
            print(f"[-] Error during Linux RAM dump: {e}")
            return False
    
    def create_metadata_file(self):
        """Create metadata file with dump information."""
        metadata_file = os.path.join(self.output_directory, "metadata.txt")
        
        metadata = f"""Kryptonite RAM Dump Metadata
===============================
Timestamp: {self.timestamp}
MD5 Hash: {self.md5_hash}
Operating System: {platform.system()} {platform.release()}
Architecture: {platform.machine()}
Python Version: {sys.version}
Dump Directory: {self.output_directory}
Created: {datetime.datetime.now().isoformat()}
"""
        
        try:
            with open(metadata_file, "w") as f:
                f.write(metadata)
            print(f"[+] Created metadata file: {metadata_file}")
            return True
        except Exception as e:
            print(f"[-] Error creating metadata file: {e}")
            return False
    
    def run(self):
        """Main execution method."""
        print("=" * 50)
        print("Kryptonite RAM Dump Tool")
        print("=" * 50)
        
        # Detect OS
        os_type = self.detect_os()
        print(f"[+] Detected OS: {os_type}")
        
        # Create output directory
        if not self.create_output_directory():
            return False
        
        # Perform RAM dump based on OS
        success = False
        if os_type == "windows":
            success = self.windows_ram_dump()
        elif os_type in ["kali", "parrot", "linux"]:
            success = self.linux_ram_dump(os_type)
        else:
            print(f"[-] Unsupported operating system: {os_type}")
            return False
        
        if success:
            # Create metadata file
            self.create_metadata_file()
            print("\n[+] RAM dump process completed successfully!")
            print(f"[+] Output directory: {self.output_directory}")
        else:
            print("\n[-] RAM dump process failed!")
        
        return success


def main():
    """Main function."""
    try:
        ram_dump = KryptoniteRamDump()
        ram_dump.run()
    except KeyboardInterrupt:
        print("\n[-] Process interrupted by user")
    except Exception as e:
        print(f"[-] Unexpected error: {e}")


if __name__ == "__main__":
    main()

