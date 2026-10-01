import Link from "next/link";

export default function NotFound() {
  return (
    <div className="mx-auto max-w-lg py-24 text-center">
      <p className="text-sm font-semibold text-accent">404</p>
      <h1 className="mt-2 text-3xl font-semibold tracking-tight text-white">This page does not exist</h1>
      <p className="mt-3 text-ink-muted">The strategy or page you are looking for is not part of this study.</p>
      <div className="mt-8 flex justify-center gap-3">
        <Link href="/" className="rounded-lg bg-white px-4 py-2 text-sm font-semibold text-canvas hover:bg-sky-100">
          Back to results
        </Link>
        <Link
          href="/methodology"
          className="rounded-lg border border-line-strong px-4 py-2 text-sm font-semibold text-white hover:bg-surface-raised"
        >
          Methodology
        </Link>
      </div>
    </div>
  );
}
