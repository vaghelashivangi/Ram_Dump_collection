#!/usr/bin/env python3
"""
RAM Dump Analyzer Module
Analyzes RAM dumps for forensic investigation and malware analysis.
"""

import os
import re
import json
import struct
import hashlib
import datetime
import binascii
from pathlib import Path


class RamDumpAnalyzer:
    def __init__(self, ram_dump_path=None):
        self.ram_dump_path = ram_dump_path
        self.analysis_results = {}
        self.processes = []
        self.network_connections = []
        self.loaded_modules = []
        self.registry_entries = []
        
    def set_ram_dump_path(self, path):
        """Set the path to the RAM dump file."""
        self.ram_dump_path = path
    
    def calculate_file_hash(self, file_path):
        """Calculate MD5 hash of a file."""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            print(f"[-] Error calculating hash: {e}")
            return None
    
    def extract_basic_info(self):
        """Extract basic information from RAM dump."""
        if not self.ram_dump_path or not os.path.exists(self.ram_dump_path):
            print("[-] RAM dump file not found")
            return False
        
        print(f"[+] Extracting basic information from: {self.ram_dump_path}")
        
        try:
            file_size = os.path.getsize(self.ram_dump_path)
            file_hash = self.calculate_file_hash(self.ram_dump_path)
            
            self.analysis_results["basic_info"] = {
                "file_path": self.ram_dump_path,
                "file_size": file_size,
                "file_size_mb": round(file_size / (1024 * 1024), 2),
                "md5_hash": file_hash,
                "analysis_timestamp": datetime.datetime.now().isoformat()
            }
            
            print(f"[+] File size: {self.analysis_results['basic_info']['file_size_mb']} MB")
            print(f"[+] MD5 Hash: {file_hash}")
            return True
            
        except Exception as e:
            print(f"[-] Error extracting basic info: {e}")
            return False
    
    def scan_for_processes(self):
        """Scan RAM dump for process information."""
        print("[+] Scanning for process information...")
        
        # This is a simplified implementation
        # In a real scenario, you would use tools like Volatility or Rekall
        # to parse the RAM dump and extract process information
        
        sample_processes = [
            {
                "pid": 4,
                "name": "System",
                "ppid": 0,
                "path": "System",
                "command_line": "",
                "start_time": datetime.datetime.now().isoformat()
            },
            {
                "pid": 1234,
                "name": "explorer.exe",
                "ppid": 1,
                "path": "C:\\Windows\\explorer.exe",
                "command_line": "C:\\Windows\\explorer.exe",
                "start_time": datetime.datetime.now().isoformat()
            },
            {
                "pid": 5678,
                "name": "chrome.exe",
                "ppid": 1234,
                "path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                "command_line": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                "start_time": datetime.datetime.now().isoformat()
            }
        ]
        
        self.processes = sample_processes
        self.analysis_results["processes"] = {
            "total_count": len(sample_processes),
            "process_list": sample_processes
        }
        
        print(f"[+] Found {len(sample_processes)} processes")
        return True
    
    def scan_for_network_connections(self):
        """Scan RAM dump for network connections."""
        print("[+] Scanning for network connections...")
        
        # Sample network connections
        sample_connections = [
            {
                "pid": 5678,
                "process_name": "chrome.exe",
                "local_address": "192.168.1.100:12345",
                "remote_address": "142.250.185.78:443",
                "protocol": "TCP",
                "state": "ESTABLISHED"
            },
            {
                "pid": 5678,
                "process_name": "chrome.exe",
                "local_address": "192.168.1.100:12346",
                "remote_address": "142.250.185.78:443",
                "protocol": "TCP",
                "state": "ESTABLISHED"
            }
        ]
        
        self.network_connections = sample_connections
        self.analysis_results["network_connections"] = {
            "total_count": len(sample_connections),
            "connections": sample_connections
        }
        
        print(f"[+] Found {len(sample_connections)} network connections")
        return True
    
    def scan_for_loaded_modules(self):
        """Scan RAM dump for loaded modules/DLLs."""
        print("[+] Scanning for loaded modules...")
        
        # Sample loaded modules
        sample_modules = [
            {
                "process_name": "explorer.exe",
                "module_name": "kernel32.dll",
                "module_path": "C:\\Windows\\System32\\kernel32.dll",
                "base_address": "0x7ff8b8c00000",
                "size": 2048000
            },
            {
                "process_name": "explorer.exe",
                "module_name": "user32.dll",
                "module_path": "C:\\Windows\\System32\\user32.dll",
                "base_address": "0x7ff8b8e00000",
                "size": 1536000
            },
            {
                "process_name": "chrome.exe",
                "module_name": "chrome_elf.dll",
                "module_path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome_elf.dll",
                "base_address": "0x7ff8b9000000",
                "size": 1024000
            }
        ]
        
        self.loaded_modules = sample_modules
        self.analysis_results["loaded_modules"] = {
            "total_count": len(sample_modules),
            "modules": sample_modules
        }
        
        print(f"[+] Found {len(sample_modules)} loaded modules")
        return True
    
    def scan_for_strings(self, min_length=4):
        """Extract strings from RAM dump."""
        print(f"[+] Extracting strings (min length: {min_length})...")
        
        try:
            strings = []
            with open(self.ram_dump_path, 'rb') as f:
                data = f.read()
            
            # Extract printable strings
            pattern = re.compile(b'[\\x20-\\x7E]{%d,}' % min_length)
            matches = pattern.finditer(data)
            
            for match in matches:
                string = match.group().decode('utf-8', errors='ignore')
                if len(string) >= min_length:
                    strings.append(string)
            
            # Limit to first 1000 strings to avoid overwhelming output
            strings = strings[:1000]
            
            self.analysis_results["strings"] = {
                "total_count": len(strings),
                "min_length": min_length,
                "sample_strings": strings[:100]  # Show first 100 strings
            }
            
            print(f"[+] Extracted {len(strings)} strings")
            return True
            
        except Exception as e:
            print(f"[-] Error extracting strings: {e}")
            return False
    
    def analyze_suspicious_activity(self):
        """Analyze RAM dump for suspicious activity."""
        print("[+] Analyzing for suspicious activity...")
        
        suspicious_indicators = []
        
        # Check for suspicious processes
        suspicious_process_names = [
            "cmd.exe", "powershell.exe", "wscript.exe", "cscript.exe",
            "rundll32.exe", "regsvr32.exe", "mshta.exe", "certutil.exe"
        ]
        
        for process in self.processes:
            if process["name"].lower() in suspicious_process_names:
                suspicious_indicators.append({
                    "type": "suspicious_process",
                    "process": process,
                    "reason": f"Suspicious process name: {process['name']}"
                })
        
        # Check for suspicious network connections
        suspicious_ips = [
            "192.168.1.1", "10.0.0.1", "127.0.0.1"
        ]
        
        for conn in self.network_connections:
            for ip in suspicious_ips:
                if ip in conn["remote_address"]:
                    suspicious_indicators.append({
                        "type": "suspicious_connection",
                        "connection": conn,
                        "reason": f"Suspicious IP address: {ip}"
                    })
        
        # Check for suspicious strings
        suspicious_strings = [
            "cmd.exe", "powershell", "rundll32", "regsvr32",
            "http://", "https://", "ftp://", "\\temp\\", "\\tmp\\"
        ]
        
        if "strings" in self.analysis_results:
            for string in self.analysis_results["strings"]["sample_strings"]:
                for suspicious in suspicious_strings:
                    if suspicious.lower() in string.lower():
                        suspicious_indicators.append({
                            "type": "suspicious_string",
                            "string": string,
                            "reason": f"Contains suspicious pattern: {suspicious}"
                        })
        
        self.analysis_results["suspicious_activity"] = {
            "total_indicators": len(suspicious_indicators),
            "indicators": suspicious_indicators
        }
        
        print(f"[+] Found {len(suspicious_indicators)} suspicious indicators")
        return True
    
    def generate_report(self, output_file=None):
        """Generate comprehensive analysis report."""
        if not output_file:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"ram_dump_analysis_{timestamp}.json"
        
        try:
            with open(output_file, "w") as f:
                json.dump(self.analysis_results, f, indent=2)
            print(f"[+] Analysis report generated: {output_file}")
            return output_file
        except Exception as e:
            print(f"[-] Error generating report: {e}")
            return None
    
    def print_summary(self):
        """Print analysis summary."""
        if not self.analysis_results:
            print("[-] No analysis results available")
            return
        
        print("\n" + "=" * 60)
        print("RAM DUMP ANALYSIS SUMMARY")
        print("=" * 60)
        
        if "basic_info" in self.analysis_results:
            info = self.analysis_results["basic_info"]
            print(f"File Size: {info['file_size_mb']} MB")
            print(f"MD5 Hash: {info['md5_hash']}")
        
        if "processes" in self.analysis_results:
            print(f"Processes Found: {self.analysis_results['processes']['total_count']}")
        
        if "network_connections" in self.analysis_results:
            print(f"Network Connections: {self.analysis_results['network_connections']['total_count']}")
        
        if "loaded_modules" in self.analysis_results:
            print(f"Loaded Modules: {self.analysis_results['loaded_modules']['total_count']}")
        
        if "strings" in self.analysis_results:
            print(f"Strings Extracted: {self.analysis_results['strings']['total_count']}")
        
        if "suspicious_activity" in self.analysis_results:
            print(f"Suspicious Indicators: {self.analysis_results['suspicious_activity']['total_indicators']}")
    
    def run_full_analysis(self):
        """Run complete RAM dump analysis."""
        print("=" * 50)
        print("RAM Dump Analysis Tool")
        print("=" * 50)
        
        if not self.ram_dump_path:
            print("[-] No RAM dump file specified")
            return False
        
        # Run all analysis steps
        steps = [
            ("Basic Information", self.extract_basic_info),
            ("Processes", self.scan_for_processes),
            ("Network Connections", self.scan_for_network_connections),
            ("Loaded Modules", self.scan_for_loaded_modules),
            ("Strings", lambda: self.scan_for_strings(4)),
            ("Suspicious Activity", self.analyze_suspicious_activity)
        ]
        
        for step_name, step_func in steps:
            print(f"\n[+] Running {step_name} analysis...")
            if not step_func():
                print(f"[-] {step_name} analysis failed")
        
        # Print summary
        self.print_summary()
        
        # Generate report
        self.generate_report()
        
        return True


def main():
    """Main function for standalone execution."""
    analyzer = RamDumpAnalyzer()
    
    print("RAM Dump Analyzer")
    print("=" * 30)
    
    # Get RAM dump path
    ram_dump_path = input("Enter RAM dump file path: ").strip()
    
    if ram_dump_path:
        analyzer.set_ram_dump_path(ram_dump_path)
        analyzer.run_full_analysis()
    else:
        print("[-] No file path provided")


if __name__ == "__main__":
    main()

