import { useState } from "react";
import "@/App.css";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Loader2, Sparkles, FileText } from "lucide-react";
import axios from "axios";
import { toast } from "sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [text, setText] = useState("");
  const [summaries, setSummaries] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSummarize = async () => {
    if (!text.trim() || text.trim().length < 10) {
      toast.error("Please enter at least 10 characters of text to summarize");
      return;
    }

    setLoading(true);
    setError("");
    setSummaries([]);

    try {
      const response = await axios.post(`${API}/summarize`, { text });
      setSummaries(response.data.summaries);
      toast.success("Text summarized successfully!");
    } catch (err) {
      const errorMsg = err.response?.data?.detail || "Failed to summarize text. Please try again.";
      setError(errorMsg);
      toast.error(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setText("");
    setSummaries([]);
    setError("");
  };

  return (
    <div className="app-container">
      <div className="content-wrapper">
        {/* Header */}
        <div className="header-section">
          <div className="header-icon">
            <Sparkles className="icon-sparkle" />
          </div>
          <h1 className="main-heading">SummarySuite</h1>
          <p className="sub-heading">AI-Powered Multi-Model Text Summarization</p>
        </div>

        {/* Input Section */}
        <Card className="input-card" data-testid="input-card">
          <CardHeader>
            <CardTitle className="card-title">
              <FileText className="inline mr-2" size={20} />
              Enter Your Text
            </CardTitle>
            <CardDescription className="card-description">
              Paste or type the text you want to summarize. We'll process it using multiple AI models.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Textarea
              data-testid="text-input"
              placeholder="Enter your text here... (minimum 10 characters)"
              value={text}
              onChange={(e) => setText(e.target.value)}
              className="text-area"
              rows={8}
            />
            <div className="button-group">
              <Button
                data-testid="summarize-button"
                onClick={handleSummarize}
                disabled={loading || !text.trim()}
                className="summarize-button"
              >
                {loading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Summarizing...
                  </>
                ) : (
                  <>
                    <Sparkles className="mr-2 h-4 w-4" />
                    Summarize Text
                  </>
                )}
              </Button>
              <Button
                data-testid="clear-button"
                onClick={handleClear}
                variant="outline"
                disabled={loading}
                className="clear-button"
              >
                Clear
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Error Alert */}
        {error && (
          <Alert variant="destructive" className="error-alert" data-testid="error-alert">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {/* Results Section */}
        {summaries.length > 0 && (
          <div className="results-section" data-testid="results-section">
            <h2 className="results-heading">Summarization Results</h2>
            <div className="summaries-grid">
              {summaries.map((summary, index) => (
                <Card
                  key={index}
                  className="summary-card"
                  data-testid={`summary-card-${index}`}
                >
                  <CardHeader>
                    <CardTitle className="model-name" data-testid={`model-name-${index}`}>
                      {summary.model_name}
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {summary.error ? (
                      <Alert variant="destructive" data-testid={`model-error-${index}`}>
                        <AlertDescription>
                          Error: {summary.error}
                        </AlertDescription>
                      </Alert>
                    ) : (
                      <p className="summary-text" data-testid={`summary-text-${index}`}>
                        {summary.summary}
                      </p>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;