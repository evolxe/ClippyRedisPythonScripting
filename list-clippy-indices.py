"""
Beautiful terminal display of Clippy indices
Shows all Clippy indices with detailed information in a formatted way
"""

import json
from datetime import datetime
from redis_manager import RedisVectorIndexManager

def print_header(text, width=70):
    """Print a beautiful header."""
    print("\n" + "=" * width)
    print(f"  {text.center(width - 4)}")
    print("=" * width)

def print_section(title, width=70):
    """Print a section divider."""
    print("\n" + "-" * width)
    print(f"  {title}")
    print("-" * width)

def format_bytes(bytes_str):
    """Format bytes to human readable."""
    if isinstance(bytes_str, str):
        return bytes_str
    try:
        bytes_val = int(bytes_str)
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_val < 1024.0:
                return f"{bytes_val:.2f} {unit}"
            bytes_val /= 1024.0
        return f"{bytes_val:.2f} PB"
    except:
        return str(bytes_str)

def print_index_card(index_name, info, width=70):
    """Print a beautiful index card."""
    print("\n" + "+" + "-" * (width - 2) + "+")
    
    # Index name
    name_display = f"[INDEX] {index_name}"
    print(f"| {name_display:<{width-4}} |")
    print("+" + "-" * (width - 2) + "+")
    
    # Type
    index_type = info.get('type', 'N/A')
    print(f"| Type:        {index_type:<{width-18}} |")
    
    # Description
    desc = info.get('description', 'N/A')
    if len(desc) > width - 18:
        desc = desc[:width-21] + "..."
    print(f"| Description: {desc:<{width-18}} |")
    
    # Created date
    created = info.get('created', 'N/A')
    if created != 'N/A':
        try:
            dt = datetime.fromisoformat(created.replace('Z', '+00:00'))
            created = dt.strftime('%Y-%m-%d %H:%M:%S')
        except:
            pass
    print(f"| Created:     {created:<{width-18}} |")
    
    # TTL
    ttl = info.get('ttl', 'N/A')
    if ttl != 'N/A':
        ttl_hours = int(ttl) // 3600
        ttl_display = f"{ttl} seconds ({ttl_hours} hours)"
    else:
        ttl_display = 'N/A'
    print(f"| TTL:         {ttl_display:<{width-18}} |")
    
    print("+" + "-" * (width - 2) + "+")

def main():
    """Display Clippy indices beautifully."""
    # Clear screen (optional, can be removed if not desired)
    # print("\033[2J\033[H", end="")
    
    print_header("CLIPPY INDICES OVERVIEW", 80)
    
    try:
        # Connect to Redis
        manager = RedisVectorIndexManager()
        
        # Get all indices
        all_indices = manager.list_indices()
        clippy_indices = sorted([idx for idx in all_indices if idx.startswith("clippy:")])
        
        if not clippy_indices:
            print("\n[WARNING] No Clippy indices found!")
            manager.close()
            return
        
        # Group indices by category
        docs_indices = [idx for idx in clippy_indices if ':docs:' in idx]
        feedback_indices = [idx for idx in clippy_indices if ':feedback:' in idx]
        
        # Print summary
        print_section("SUMMARY", 80)
        print(f"\n  Total Clippy Indices: {len(clippy_indices)}")
        print(f"  +-- Documentation: {len(docs_indices)} indices")
        print(f"  +-- Feedback:      {len(feedback_indices)} indices")
        
        # Print Documentation indices
        if docs_indices:
            print_section("DOCUMENTATION INDICES", 80)
            for idx_name in docs_indices:
                info = manager.get_index_info(idx_name)
                if info:
                    print_index_card(idx_name, info, 80)
        
        # Print Feedback indices
        if feedback_indices:
            print_section("FEEDBACK INDICES", 80)
            for idx_name in feedback_indices:
                info = manager.get_index_info(idx_name)
                if info:
                    print_index_card(idx_name, info, 80)
        
        # Memory information
        print_section("MEMORY INFORMATION", 80)
        memory_info = manager.get_memory_info()
        print(f"\n  Used Memory:      {memory_info.get('used_memory', 'N/A')}")
        print(f"  Peak Memory:     {memory_info.get('used_memory_peak', 'N/A')}")
        print(f"  Max Memory:      {memory_info.get('maxmemory', 'N/A')}")
        print(f"  Eviction Policy: {memory_info.get('maxmemory_policy', 'N/A')}")
        
        # Connection info
        print_section("CONNECTION", 80)
        print(f"\n  Host: {manager.host}:{manager.port}")
        print(f"  SSL: {'Enabled' if manager.ssl else 'Disabled'}")
        print(f"  Database: {manager.db}")
        
        # Footer
        print_header("END OF REPORT", 80)
        print("\n")
        
        manager.close()
        
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

