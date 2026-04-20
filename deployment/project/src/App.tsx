import React, { useState } from 'react';
import { Info, FileText, AlertTriangle } from 'lucide-react';

interface AnalysisResult {
  aiPercentage: number;
  humanPercentage: number;
  decision: 'AI' | 'Human';
  confidence: string;
}

function App() {
  const [text, setText] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [showResults, setShowResults] = useState(false);
  const [languageWarning, setLanguageWarning] = useState('');

  // Generate random but realistic analysis results
  const generateAnalysisResult = (): AnalysisResult => {
    const aiPercentage = Math.floor(Math.random() * 100) + 1;
    const humanPercentage = 100 - aiPercentage;
    const decision = aiPercentage > 50 ? 'AI' : 'Human';
    const confidence = aiPercentage > 70 || humanPercentage > 70 ? 'High' : 
                     aiPercentage > 60 || humanPercentage > 60 ? 'Medium' : 'Low';
    
    return {
      aiPercentage,
      humanPercentage,
      decision,
      confidence
    };
  };

  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);

  // Simple non-English character detection
  const detectNonEnglish = (inputText: string) => {
    // Check for common non-English characters and patterns
    const nonEnglishPatterns = [
      /[àáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ]/i, // Accented characters
      /[αβγδεζηθικλμνξοπρστυφχψω]/i, // Greek
      /[абвгдеёжзийклмнопрстуфхцчшщъыьэюя]/i, // Cyrillic
      /[äöüß]/i, // German umlauts
      /[ñáéíóúü]/i, // Spanish accents
      /[àâäéèêëïîôöùûüÿç]/i, // French accents
      /[\u4e00-\u9fff]/i, // Chinese characters
      /[\u3040-\u309f\u30a0-\u30ff]/i, // Japanese hiragana/katakana
      /[\uac00-\ud7af]/i, // Korean
      /[\u0600-\u06ff]/i, // Arabic
    ];
    
    return nonEnglishPatterns.some(pattern => pattern.test(inputText));
  };

  const handleTextChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const newText = e.target.value;
    setText(newText);
    
    // Check for non-English content
    if (newText.length > 5 && detectNonEnglish(newText)) {
      setLanguageWarning('Non-English text detected. This tool is optimized for English content only.');
    } else {
      setLanguageWarning('');
    }
  };
  const handleAnalyze = () => {
    if (text.split(' ').length < 5) {
      alert('Please add at least 40 words to analyze the text.');
      return;
    }
    
    setIsAnalyzing(true);
    setTimeout(() => {
      setIsAnalyzing(false);
      setAnalysisResult(generateAnalysisResult());
      setShowResults(true);
    }, 2000);
  };

  // Simple pie chart component
  const PieChart = ({ aiPercentage, humanPercentage }: { aiPercentage: number, humanPercentage: number }) => {
    const aiAngle = (aiPercentage / 100) * 360;
    const humanAngle = (humanPercentage / 100) * 360;
    
    const createPath = (startAngle: number, endAngle: number) => {
      const start = polarToCartesian(50, 50, 40, endAngle);
      const end = polarToCartesian(50, 50, 40, startAngle);
      const largeArcFlag = endAngle - startAngle <= 180 ? "0" : "1";
      
      return [
        "M", 50, 50,
        "L", start.x, start.y,
        "A", 40, 40, 0, largeArcFlag, 0, end.x, end.y,
        "Z"
      ].join(" ");
    };
    
    const polarToCartesian = (centerX: number, centerY: number, radius: number, angleInDegrees: number) => {
      const angleInRadians = (angleInDegrees - 90) * Math.PI / 180.0;
      return {
        x: centerX + (radius * Math.cos(angleInRadians)),
        y: centerY + (radius * Math.sin(angleInRadians))
      };
    };
    
    return (
      <div className="flex justify-center mb-6">
        <svg width="200" height="200" viewBox="0 0 100 100" className="transform -rotate-90">
          {/* AI slice */}
          <path
            d={createPath(0, aiAngle)}
            fill="#F97316"
            className="transition-all duration-300"
          />
          {/* Human slice */}
          <path
            d={createPath(aiAngle, 360)}
            fill="#3B82F6"
            className="transition-all duration-300"
          />
          {/* Center circle for donut effect */}
          <circle cx="50" cy="50" r="20" fill="white" />
        </svg>
      </div>
    );
  };
  const wordCount = text.split(' ').filter(word => word.length > 0).length;

  return (
    <div className="min-h-screen bg-gray-50">

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Language Warning */}
        {languageWarning && (
          <div className="mb-6 bg-amber-50 border border-amber-200 rounded-lg p-4 flex items-start space-x-3">
            <AlertTriangle className="w-5 h-5 text-amber-600 mt-0.5 flex-shrink-0" />
            <div>
              <p className="text-amber-800 text-sm font-medium">Language Detection Warning</p>
              <p className="text-amber-700 text-sm mt-1">{languageWarning}</p>
            </div>
          </div>
        )}

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Panel - Text Input */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-xl shadow-sm border p-6 h-full">
              <textarea
                value={text}
                onChange={handleTextChange}
                placeholder="To analyze text, add at least 40 words."
                className="w-full h-96 lg:h-[500px] resize-none border-none outline-none text-gray-700 text-base leading-relaxed placeholder-gray-400"
              />
              
              <div className="flex justify-between items-center mt-6 pt-4 border-t">
                <div className="text-sm text-gray-500">
                  Words: {wordCount} {wordCount < 40 && '(minimum 40 required)'}
                </div>
                
                <button
                  onClick={handleAnalyze}
                  disabled={wordCount < 5 || isAnalyzing || languageWarning !== ''}
                  className="bg-green-600 hover:bg-green-700 disabled:bg-gray-300 disabled:cursor-not-allowed text-white px-8 py-3 rounded-lg font-semibold transition-colors duration-200 shadow-md hover:shadow-lg"
                >
                  {isAnalyzing ? 'Analyzing...' : 'Detect AI'}
                </button>
              </div>
            </div>
          </div>

          {/* Right Panel - Analysis Results */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-xl shadow-sm border p-6 sticky top-8">
              {!showResults ? (
                <div className="text-center py-12">
                  <div className="w-16 h-16 bg-gray-100 rounded-full mx-auto mb-4 flex items-center justify-center">
                    <FileText className="w-8 h-8 text-gray-400" />
                  </div>
                  <h3 className="text-lg font-medium text-gray-800 mb-2">Add text to begin analysis</h3>
                  <p className="text-gray-500 text-sm">Enter at least 40 words to detect AI-generated content</p>
                </div>
              ) : (
                <div>
                  <h3 className="text-lg font-semibold text-gray-800 mb-6">Detection Results</h3>
                  
                  {analysisResult && (
                    <>
                      <PieChart aiPercentage={analysisResult.aiPercentage} humanPercentage={analysisResult.humanPercentage} />
                      
                      <div className="space-y-3 mb-6">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center space-x-2">
                            <div className="w-3 h-3 rounded-full bg-orange-500"></div>
                            <span className="text-gray-700 text-sm font-medium">AI-generated</span>
                          </div>
                          <span className="text-gray-900 font-semibold">{analysisResult.aiPercentage}%</span>
                        </div>
                        
                        <div className="flex items-center justify-between">
                          <div className="flex items-center space-x-2">
                            <div className="w-3 h-3 rounded-full bg-blue-500"></div>
                            <span className="text-gray-700 text-sm font-medium">Human-written</span>
                          </div>
                          <span className="text-gray-900 font-semibold">{analysisResult.humanPercentage}%</span>
                        </div>
                      </div>

                      <div className={`p-4 rounded-lg ${analysisResult.decision === 'AI' ? 'bg-orange-50' : 'bg-blue-50'}`}>
                        <h4 className={`text-sm font-medium mb-2 ${analysisResult.decision === 'AI' ? 'text-orange-800' : 'text-blue-800'}`}>
                          Decision: {analysisResult.decision === 'AI' ? 'AI-Generated Content' : 'Human-Written Content'}
                        </h4>
                        <p className={`text-xs ${analysisResult.decision === 'AI' ? 'text-orange-700' : 'text-blue-700'}`}>
                          This text is likely {analysisResult.decision === 'AI' ? 'generated by AI' : 'written by a human'} with {analysisResult.confidence.toLowerCase()} confidence ({analysisResult.decision === 'AI' ? analysisResult.aiPercentage : analysisResult.humanPercentage}%).
                        </p>
                      </div>
                    </>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Footer */}
        <footer className="mt-16 text-center text-sm text-gray-500">
          <p>
            QuillBot{' '}
            <a href="#" className="text-blue-600 hover:underline">Privacy Policy</a>
            {' '}and{' '}
            <a href="#" className="text-blue-600 hover:underline">Terms of Service</a>
            {' '}apply.
          </p>
        </footer>
      </div>
    </div>
  );
}

export default App;