export type DailyReportSummary = {
  workItems: string[];
  personnelCount: number | null;
  issues: string[];
  progress: string;
};

export type DailyReportResponse = {
  siteName: string;
  date: string;
  summary: DailyReportSummary;
  status: string;
};
