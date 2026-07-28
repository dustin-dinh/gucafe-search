import { Link } from "react-router";

export function Header() {
  return (
    <header className="border-b border-coffee-100 bg-cream/95 backdrop-blur">
      <div className="mx-auto flex max-w-[1500px] items-center justify-between px-4 py-4 sm:px-6">
        <Link
          to="/"
          className="flex items-center gap-3 rounded-lg focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-coffee-500"
        >
          <span className="grid h-10 w-10 place-items-center rounded-full bg-coffee-900 text-lg text-white">
            ☕
          </span>
          <span className="text-2xl font-black tracking-tight text-coffee-900">
            Gu<span className="text-coffee-500">Cafe</span>
          </span>
        </Link>
        <p className="hidden text-sm text-stone-600 sm:block">
          Tìm đúng quán, đúng gu.
        </p>
      </div>
    </header>
  );
}
