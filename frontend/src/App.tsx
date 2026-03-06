import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Shell from './components/layout/Shell'
import ExperimentsPage from './pages/ExperimentsPage'
import ExperimentDetailPage from './pages/ExperimentDetailPage'
import RunDashboardPage from './pages/RunDashboardPage'
import TraceViewerPage from './pages/TraceViewerPage'
import SignalsPage from './pages/SignalsPage'
import AnalysisPage from './pages/AnalysisPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Shell />}>
          <Route index element={<Navigate to="/experiments" replace />} />
          <Route path="experiments" element={<ExperimentsPage />} />
          <Route path="experiments/:id" element={<ExperimentDetailPage />} />
          <Route path="runs/:runId" element={<RunDashboardPage />} />
          <Route path="traces/:runId" element={<TraceViewerPage />} />
          <Route path="signals" element={<SignalsPage />} />
          <Route path="analysis" element={<AnalysisPage />} />
          <Route path="runs" element={<RunDashboardPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
