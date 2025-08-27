#!/bin/bash

# Kryptonite RAM Dump Tool - Linux Launcher
# This script provides an easy way to run the RAM dump tool on Linux systems

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[+]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[-]${NC} $1"
}

# Function to show help
show_help() {
    cat << EOF
Kryptonite RAM Dump Tool - Linux Launcher
=========================================

Usage:
    ./run_ram_dump.sh                    # Run RAM dump collection
    ./run_ram_dump.sh --analyze          # Run analysis on existing dump
    ./run_ram_dump.sh --analyze /path/to/dump.mem
    ./run_ram_dump.sh --help             # Show this help message

Options:
    --help      Show this help message
    --analyze   Run analysis instead of collection
    --dump-file Specify RAM dump file for analysis

Examples:
    ./run_ram_dump.sh
    ./run_ram_dump.sh --analyze
    ./run_ram_dump.sh --analyze /path/to/dump.mem
EOF
}

# Function to detect Linux distribution
detect_distro() {
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        echo "$ID"
    else
        echo "unknown"
    fi
}

# Function to check dependencies
check_dependencies() {
    print_status "Checking dependencies..."
    
    # Check if Python 3 is available
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 not found. Please install Python 3.x"
        exit 1
    fi
    
    python_version=$(python3 --version 2>&1)
    print_status "Python found: $python_version"
    
    # Check if running as root (required for kernel modules)
    if [ "$EUID" -ne 0 ]; then
        print_warning "Not running as root. Some features may not work properly."
        print_warning "Consider running with sudo for full functionality."
        echo
    fi
    
    # Check for kernel module files
    distro=$(detect_distro)
    if [ "$distro" = "kali" ]; then
        if [ ! -f "Kali.ko" ]; then
            print_warning "Kali.ko kernel module not found in current directory"
        fi
    elif [ "$distro" = "parrot" ]; then
        if [ ! -f "Parrot.ko" ]; then
            print_warning "Parrot.ko kernel module not found in current directory"
        fi
    else
        if [ ! -f "Kali.ko" ] && [ ! -f "Parrot.ko" ]; then
            print_warning "No kernel module files found in current directory"
        fi
    fi
}

# Function to start RAM dump
start_ram_dump() {
    print_status "Starting Kryptonite RAM Dump Tool..."
    
    check_dependencies
    
    # Run the Python script
    if python3 kryptonite_ram_dump.py; then
        print_status "RAM dump completed successfully"
    else
        print_error "RAM dump failed"
        exit 1
    fi
}

# Function to start analysis
start_analysis() {
    local dump_file="$1"
    
    print_status "Starting RAM Dump Analysis..."
    
    if [ -z "$dump_file" ]; then
        # Find the most recent dump directory
        latest_dir=$(find . -maxdepth 1 -type d -name "[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]_[0-9][0-9][0-9][0-9][0-9][0-9]_[a-f0-9][a-f0-9][a-f0-9][a-f0-9][a-f0-9][a-f0-9][a-f0-9][a-f0-9]" | sort | tail -n 1)
        
        if [ -z "$latest_dir" ]; then
            print_error "No RAM dump directories found. Please run collection first."
            exit 1
        fi
        
        # Find .mem file in the latest directory
        mem_file=$(find "$latest_dir" -name "*.mem" | head -n 1)
        
        if [ -z "$mem_file" ]; then
            print_error "No .mem files found in latest dump directory."
            exit 1
        fi
        
        dump_file="$mem_file"
        print_warning "Using latest dump file: $dump_file"
    fi
    
    if [ ! -f "$dump_file" ]; then
        print_error "Dump file not found: $dump_file"
        exit 1
    fi
    
    # Run the analysis script
    analyzer_path="Ram Dump/ram_dump_analyzer.py"
    if [ -f "$analyzer_path" ]; then
        python3 "$analyzer_path"
    else
        print_error "Analysis script not found: $analyzer_path"
        exit 1
    fi
}

# Main execution
case "${1:-}" in
    --help|-h)
        show_help
        exit 0
        ;;
    --analyze)
        start_analysis "$2"
        ;;
    "")
        start_ram_dump
        ;;
    *)
        print_error "Unknown option: $1"
        show_help
        exit 1
        ;;
esac

