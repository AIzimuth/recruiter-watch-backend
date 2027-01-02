import { useEffect, useRef } from "react";
import { Link, NavLink, Route, Routes, useLocation } from "react-router";
import { useTitle } from "./lib";
import Companies from "./pages/Companies";
import CompanyPage from "./pages/Company";
import Match from "./pages/Match";
import Quality from "./pages/Quality";

function NotFound() {
  useTitle("Page not found");
  return <><h1>Page not found</h1><p><Link to="/">Go to the start page</Link></p></>;
}

export default function App() {
  const { pathname } = useLocation();
  const main = useRef<HTMLElement>(null);
  const shown = useRef(pathname);
  useEffect(() => {
    // After a page change move focus and scroll to the new content, but not on the first load
    if (shown.current === pathname) return;
    shown.current = pathname;
    window.scrollTo(0, 0);
    main.current?.focus({ preventScroll: true });
  }, [pathname]);

  return (
    <>
      <a href="#main" className="skip">Skip to content</a>
      <header>
        <Link to="/" className="brand">RecruiterWatch</Link>
        <nav aria-label="Primary">
          <NavLink to="/" end>Match</NavLink>
          <NavLink to="/companies">Companies</NavLink>
          <NavLink to="/quality">Quality</NavLink>
        </nav>
      </header>
      <main id="main" ref={main} tabIndex={-1}>
        <Routes>
          <Route path="/" element={<Match />} />
          <Route path="/companies" element={<Companies />} />
          <Route path="/companies/:id" element={<CompanyPage />} />
          <Route path="/quality" element={<Quality />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <footer>
        <p>Demo project. All companies, reviews and resumes are fictional.</p>
        <a href="https://github.com/AIzimuth/recruiter-watch-backend">Source code on GitHub</a>
      </footer>
    </>
  );
}
