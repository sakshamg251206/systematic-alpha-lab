import Link from "next/link";

import { DATA_URL } from "@/lib/constants";
import { longDate } from "@/lib/format";

export default function SiteFooter({ dataEnd }: { dataEnd: string }) {
  return (
    <footer className="mt-20 border-t border-line">
      <div className="mx-auto grid max-w-6xl gap-6 px-4 py-10 text-sm text-ink-faint sm:grid-cols-[1fr_auto] sm:px-6">
        <div className="max-w-xl space-y-2">
          <p className="font-medium text-ink-muted">Systematic Alpha Lab</p>
          <p>
            A historical simulation for research and education. Past performance does not predict future results, and
            nothing here is investment advice.
          </p>
        </div>
        <div className="space-y-2 sm:text-right">
          <p>Market data through {longDate(dataEnd)}</p>
          <p className="flex gap-4 sm:justify-end">
            <Link href="/methodology" className="hover:text-white">
              Methodology
            </Link>
            <a href={DATA_URL} className="hover:text-white" download>
              Download results (JSON)
            </a>
          </p>
        </div>
      </div>
    </footer>
  );
}
