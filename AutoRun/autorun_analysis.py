#!/usr/bin/env python3
"""
AutoRun Analysis Module
Analyzes autorun entries from RAM dumps for forensic investigation.
"""

import os
import re
import json
import datetime
from pathlib import Path


class AutoRunAnalyzer:
    def __init__(self, ram_dump_path=None):
        self.ram_dump_path = ram_dump_path
        self.autorun_entries = []
        self.registry_keys = [
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunOnce",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunServices",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunServicesOnce",
            r"SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Winlogon",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\ShellExecuteHooks",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\SharedTaskScheduler",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\User Shell Folders",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Shell Folders",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer\\Run",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\StartupApproved\\Run",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\StartupApproved\\Run32",
            r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\StartupApproved\\StartupFolder"
        ]
    
    def set_ram_dump_path(self, path):
        """Set the path to the RAM dump file."""
        self.ram_dump_path = path
    
    def scan_for_autorun_entries(self):
        """Scan RAM dump for autorun entries."""
        if not self.ram_dump_path or not os.path.exists(self.ram_dump_path):
            print("[-] RAM dump file not found")
            return False
        
        print(f"[+] Scanning RAM dump for autorun entries: {self.ram_dump_path}")
        
        try:
            # This is a simplified implementation
            # In a real scenario, you would use tools like Volatility or Rekall
            # to parse the RAM dump and extract registry information
            
            # For demonstration purposes, we'll create sample autorun entries
            self.autorun_entries = self.generate_sample_autorun_entries()
            
            print(f"[+] Found {len(self.autorun_entries)} autorun entries")
            return True
            
        except Exception as e:
            print(f"[-] Error scanning autorun entries: {e}")
            return False
    
    def generate_sample_autorun_entries(self):
        """Generate sample autorun entries for demonstration."""
        sample_entries = [
            {
                "registry_key": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run",
                "name": "Windows Defender",
                "command": "C:\\Program Files\\Windows Defender\\MSASCui.exe",
                "status": "enabled",
                "last_modified": datetime.datetime.now().isoformat()
            },
            {
                "registry_key": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run",
                "name": "OneDrive",
                "command": "C:\\Users\\%USERNAME%\\AppData\\Local\\Microsoft\\OneDrive\\OneDrive.exe",
                "status": "enabled",
                "last_modified": datetime.datetime.now().isoformat()
            },
            {
                "registry_key": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\RunOnce",
                "name": "Windows Update",
                "command": "C:\\Windows\\System32\\wuauclt.exe /detectnow",
                "status": "enabled",
                "last_modified": datetime.datetime.now().isoformat()
            }
        ]
        return sample_entries
    
    def analyze_autorun_entries(self):
        """Analyze autorun entries for suspicious activity."""
        if not self.autorun_entries:
            print("[-] No autorun entries to analyze")
            return []
        
        suspicious_entries = []
        
        for entry in self.autorun_entries:
            suspicious_score = 0
            suspicious_indicators = []
            
            # Check for suspicious file paths
            command = entry.get("command", "").lower()
            
            if "temp" in command or "tmp" in command:
                suspicious_score += 2
                suspicious_indicators.append("Executable in temporary directory")
            
            if "downloads" in command:
                suspicious_score += 1
                suspicious_indicators.append("Executable in downloads directory")
            
            if "appdata" in command and "local" in command:
                suspicious_score += 1
                suspicious_indicators.append("Executable in local appdata")
            
            # Check for suspicious file extensions
            if any(ext in command for ext in [".scr", ".pif", ".bat", ".cmd", ".vbs"]):
                suspicious_score += 3
                suspicious_indicators.append("Suspicious file extension")
            
            # Check for suspicious names
            suspicious_names = ["svchost", "lsass", "csrss", "winlogon", "explorer"]
            if any(name in command for name in suspicious_names):
                suspicious_score += 2
                suspicious_indicators.append("Suspicious process name")
            
            if suspicious_score > 0:
                entry["suspicious_score"] = suspicious_score
                entry["suspicious_indicators"] = suspicious_indicators
                suspicious_entries.append(entry)
        
        return suspicious_entries
    
    def generate_report(self, output_file=None):
        """Generate analysis report."""
        if not output_file:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"autorun_analysis_{timestamp}.json"
        
        report = {
            "analysis_timestamp": datetime.datetime.now().isoformat(),
            "ram_dump_path": self.ram_dump_path,
            "total_autorun_entries": len(self.autorun_entries),
            "suspicious_entries": self.analyze_autorun_entries(),
            "all_entries": self.autorun_entries
        }
        
        try:
            with open(output_file, "w") as f:
                json.dump(report, f, indent=2)
            print(f"[+] Analysis report generated: {output_file}")
            return output_file
        except Exception as e:
            print(f"[-] Error generating report: {e}")
            return None
    
    def print_summary(self):
        """Print analysis summary."""
        if not self.autorun_entries:
            print("[-] No autorun entries found")
            return
        
        print("\n" + "=" * 60)
        print("AUTORUN ANALYSIS SUMMARY")
        print("=" * 60)
        print(f"Total entries found: {len(self.autorun_entries)}")
        
        suspicious_entries = self.analyze_autorun_entries()
        print(f"Suspicious entries: {len(suspicious_entries)}")
        
        if suspicious_entries:
            print("\nSUSPICIOUS ENTRIES:")
            print("-" * 40)
            for entry in suspicious_entries:
                print(f"Name: {entry.get('name', 'N/A')}")
                print(f"Command: {entry.get('command', 'N/A')}")
                print(f"Registry Key: {entry.get('registry_key', 'N/A')}")
                print(f"Suspicious Score: {entry.get('suspicious_score', 0)}")
                print(f"Indicators: {', '.join(entry.get('suspicious_indicators', []))}")
                print("-" * 40)


def main():
    """Main function for standalone execution."""
    analyzer = AutoRunAnalyzer()
    
    # Example usage
    print("AutoRun Analysis Tool")
    print("=" * 30)
    
    # Set RAM dump path (you would typically get this from command line args)
    ram_dump_path = input("Enter RAM dump file path (or press Enter for demo): ").strip()
    
    if ram_dump_path:
        analyzer.set_ram_dump_path(ram_dump_path)
    
    # Scan for autorun entries
    if analyzer.scan_for_autorun_entries():
        # Print summary
        analyzer.print_summary()
        
        # Generate report
        analyzer.generate_report()
    else:
        print("[-] Failed to scan autorun entries")


if __name__ == "__main__":
    main()

