#!/usr/bin/env python3
"""Space Machine — Multi-Domain AI Infrastructure Site Selection Engine

Usage:
  python run.py                          # Run with defaults (all domains)
  python run.py --domain leo             # LEO only
  python run.py --domain moon            # Moon only
  python run.py --domain mars            # Mars only
  python run.py --storage 100            # 100 PB storage
  python run.py --budget 5e9             # $5B budget
  python run.py --type batch_training    # Batch training workload
"""

import argparse
import http.server
import os
import sys
import threading
import webbrowser

from spacemachine.models import Workload
from spacemachine.scoring import evaluate_sites, print_results
from spacemachine.visualize import generate_html


WORKLOAD_PRESETS = {
    "archival": {
        "power": 0.15, "cooling": 0.10, "communication": 0.20,
        "terrain": 0.10, "resource": 0.10, "radiation": 0.15, "cost": 0.20,
    },
    "batch_training": {
        "power": 0.25, "cooling": 0.25, "communication": 0.10,
        "terrain": 0.10, "resource": 0.05, "radiation": 0.15, "cost": 0.10,
    },
    "disaster_recovery": {
        "power": 0.15, "cooling": 0.10, "communication": 0.25,
        "terrain": 0.15, "resource": 0.05, "radiation": 0.10, "cost": 0.20,
    },
    "inference": {
        "power": 0.20, "cooling": 0.20, "communication": 0.20,
        "terrain": 0.05, "resource": 0.05, "radiation": 0.15, "cost": 0.15,
    },
}


def main():
    parser = argparse.ArgumentParser(
        description="Space Machine — Multi-Domain AI Infrastructure Site Selection"
    )
    parser.add_argument("--domain", choices=["leo", "moon", "mars", "all"],
                        default="all", help="Domain to analyze (default: all)")
    parser.add_argument("--storage", type=float, default=50,
                        help="Storage in PB (default: 50)")
    parser.add_argument("--budget", type=float, default=2e9,
                        help="Budget in USD (default: 2B)")
    parser.add_argument("--years", type=int, default=10,
                        help="Time horizon in years (default: 10)")
    parser.add_argument("--type", choices=WORKLOAD_PRESETS.keys(),
                        default="archival", help="Workload type (default: archival)")
    parser.add_argument("--priority",
                        choices=["power", "cooling", "communication",
                                 "terrain", "resource", "radiation", "cost"],
                        help="Boost a specific priority")
    parser.add_argument("--top", type=int, default=8,
                        help="Show top N sites (default: 8)")
    parser.add_argument("--no-viz", action="store_true",
                        help="Skip 3D visualization")
    parser.add_argument("--output", type=str,
                        default="space_machine_analysis.html",
                        help="Output HTML path")
    parser.add_argument("--cesium-token", type=str, default="",
                        help="Cesium ion access token")
    args = parser.parse_args()

    # Build workload
    priorities = WORKLOAD_PRESETS[args.type].copy()
    if args.priority:
        for k in priorities:
            priorities[k] *= 0.7
        priorities[args.priority] = 0.40

    workload = Workload(
        storage_pb=args.storage,
        workload_type=args.type,
        budget_usd=args.budget,
        time_horizon_years=args.years,
        priorities=priorities,
    )

    # Header
    print()
    print("  🚀 S P A C E   M A C H I N E")
    print("  Multi-Domain AI Infrastructure Site Selection")
    print()
    domain_label = args.domain.upper() if args.domain != "all" else "LEO + MOON + MARS"
    print(f"  Domain:     {domain_label}")
    print(f"  Workload:   {args.type.replace('_', ' ').title()}")
    print(f"  Storage:    {args.storage:.0f} PB")
    print(f"  Budget:     ${args.budget/1e9:.1f}B over {args.years} years")
    if args.priority:
        print(f"  Priority:   {args.priority.replace('_', ' ').title()} (boosted)")
    print()

    # Run analysis
    if args.domain == "all":
        print("  Analyzing 22 candidate sites across LEO, Moon, and Mars...")
    else:
        count = {"leo": 6, "moon": 8, "mars": 8}.get(args.domain, 0)
        print(f"  Analyzing {count} candidate sites in {args.domain.upper()}...")
    print()

    results = evaluate_sites(workload, domain=args.domain)
    print_results(results, top_n=args.top)

    # Generate visualization
    if not args.no_viz:
        # Always evaluate all domains for visualization
        if args.domain != "all":
            all_results = evaluate_sites(workload, domain="all")
        else:
            all_results = results

        output_path = os.path.abspath(args.output)
        cesium_token = args.cesium_token or os.environ.get("CESIUM_TOKEN", "")
        generate_html(all_results, output_path, cesium_token=cesium_token)
        print(f"\n  🌐 3D visualization saved to: {output_path}")

        # Start local HTTP server (required for Cesium workers)
        output_dir = os.path.dirname(output_path)
        output_file = os.path.basename(output_path)
        port = 8234

        handler = http.server.SimpleHTTPRequestHandler
        httpd = http.server.HTTPServer(("", port), handler)
        # Change to output directory so the server serves from there
        os.chdir(output_dir)

        server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        server_thread.start()

        url = f"http://localhost:{port}/{output_file}"
        print(f"  🖥️  Local server: {url}")
        webbrowser.open(url)

        print()
        print("  Press Ctrl+C to stop the server")
        try:
            server_thread.join()
        except KeyboardInterrupt:
            print("\n  Server stopped.")
            httpd.shutdown()

    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
