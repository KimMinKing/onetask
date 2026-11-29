"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { readStudyCheckpoint, saveStudyCheckpoint, STORY_COURSES, type StoryCourse } from "@/lib/studyCheckpoint";

const studyPaths = [
  "/daily-course", "/words", "/hsk5", "/english-phrases", "/english-basics",
  "/sqld", "/network", "/cpp", "/csharp", "/rust", "/python",
  "/math", "/spring", "/practice", "/mistakes",
];

export function StudyExitNav() {
  const pathname = usePathname();
  const isStudyPage = studyPaths.some(path => pathname === path || pathname.startsWith(`${path}/`));
  if (!isStudyPage) return null;

  const pauseCurrentLesson = () => {
    const subject = (Object.keys(STORY_COURSES) as StoryCourse[])
      .find(key => STORY_COURSES[key].path === pathname);
    if (!subject) return;
    const checkpoint = readStudyCheckpoint(subject);
    if (checkpoint) saveStudyCheckpoint({ ...checkpoint, paused: true });
  };

  return <nav aria-label="학습 화면 나가기" className="sticky top-0 z-40 flex justify-end gap-2 border-b border-white/10 bg-dark-400/95 px-4 py-2 backdrop-blur">
    <Link href="/learn" onClick={pauseCurrentLesson} className="rounded-lg border border-white/15 px-3 py-2 text-xs font-semibold text-stone-200 hover:border-white/40 hover:bg-white/5 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-400">
      학습 선택
    </Link>
    <Link href="/" onClick={pauseCurrentLesson} className="rounded-lg bg-emerald-700 px-3 py-2 text-xs font-bold text-white hover:bg-emerald-600 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-400">
      홈으로 나가기
    </Link>
  </nav>;
}
