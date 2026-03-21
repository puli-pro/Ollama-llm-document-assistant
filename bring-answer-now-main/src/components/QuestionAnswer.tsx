
import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { toast } from 'sonner';
import { ArrowRight, Search, MessageSquare } from 'lucide-react';

interface AIResponse {
  answer: string;
}

interface QuestionAnswerProps {
  isDocumentsUploaded: boolean;
}

const QuestionAnswer: React.FC<QuestionAnswerProps> = ({ isDocumentsUploaded }) => {
  const [question, setQuestion] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [response, setResponse] = useState<AIResponse | null>(null);

  const handleSubmit = async () => {
    if (!question.trim()) {
      toast.error('Please enter a question');
      return;
    }

    if (!isDocumentsUploaded) {
      toast.error('Please upload documents first');
      return;
    }

    setIsLoading(true);
    
    try {
      const apiResponse = await fetch('http://localhost:5000/ask', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: question.trim() }),
      });

      const data = await apiResponse.json();
      if (!apiResponse.ok) {
        throw new Error(data.error || 'Failed to get an answer.');
      }

      setResponse({ answer: data.answer || 'No answer returned from backend.' });
      
    } catch (error) {
      console.error('Error submitting question:', error);
      const message = error instanceof Error ? error.message : 'Failed to get an answer. Please try again.';
      toast.error(message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Card className="w-full h-full shadow-soft border-t-4 border-t-light-blue-400 backdrop-blur-sm bg-white/90">
      <CardHeader className="pb-3">
        <CardTitle className="text-2xl font-bold text-center text-light-blue-600">Ask Your Question?</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          <div>
            <label htmlFor="question" className="block text-sm font-medium mb-1 text-gray-700">
              Text Here
            </label>
            <div className="flex space-x-2">
              <div className="relative flex-1">
                <Input
                  id="question"
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Type your question here..."
                  className="pl-10 border-light-blue-200 focus:border-light-blue-400 shadow-sm"
                  disabled={isLoading}
                />
                <Search className="absolute left-3 top-[50%] transform -translate-y-1/2 h-4 w-4 text-light-blue-400" />
              </div>
              <Button 
                onClick={handleSubmit}
                disabled={isLoading || !question.trim()}
                className="bg-light-blue-500 hover:bg-light-blue-600 shadow-md hover:shadow-lg transition-all"
              >
                {isLoading ? 
                  <span className="flex items-center">
                    <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Processing...
                  </span> 
                  : (
                    <>
                      Submit Question
                      <ArrowRight className="ml-2 h-4 w-4" />
                    </>
                  )
                }
              </Button>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium mb-1 text-gray-700">
              Response Here
            </label>
            <div className="bg-white border border-light-blue-100 rounded-lg p-4 min-h-[300px] shadow-inner">
              {response ? (
                <div className="space-y-4">
                  <div>
                    <h3 className="font-semibold text-lg mb-2 text-light-blue-700 flex items-center gap-2">
                      <MessageSquare className="h-5 w-5" /> 
                      Final Answer
                    </h3>
                    <p className="text-gray-700 bg-light-blue-50 p-3 rounded-md border-l-4 border-light-blue-400 whitespace-pre-wrap">{response.answer}</p>
                  </div>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center h-full text-gray-400 space-y-3 py-10">
                  <MessageSquare className="h-16 w-16 text-light-blue-200" />
                  <p className="italic">AI responses will appear here after you submit a question</p>
                  {!isDocumentsUploaded && (
                    <Badge variant="outline" className="bg-yellow-50 text-yellow-600 border-yellow-200">
                      Please upload documents first
                    </Badge>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default QuestionAnswer;
