
import React, { useState } from 'react';
import DocumentUploader from '@/components/DocumentUploader';
import QuestionAnswer from '@/components/QuestionAnswer';
import { useIsMobile } from '@/hooks/use-mobile';

interface UploadedFile {
  id: string;
  name: string;
  size: number;
}

const Index = () => {
  const [documentsUploaded, setDocumentsUploaded] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
  const isMobile = useIsMobile();

  const handleUploadComplete = (files: UploadedFile[]) => {
    setUploadedFiles(files);
    setDocumentsUploaded(true);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-white to-blue-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <header className="mb-8 text-center">
          <h1 className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-light-blue-500 to-light-blue-600">Internal AI Assistant</h1>
          <p className="mt-2 text-lg text-gray-600">Upload documents and ask questions about your content</p>
        </header>

        <div className={`grid gap-6 ${isMobile ? 'grid-cols-1' : 'grid-cols-2'}`}>
          <div className="h-full transform hover:scale-[1.02] transition-transform duration-300">
            <DocumentUploader onUploadComplete={handleUploadComplete} />
          </div>
          <div className="h-full transform hover:scale-[1.02] transition-transform duration-300">
            <QuestionAnswer isDocumentsUploaded={documentsUploaded} />
          </div>
        </div>
        
        <footer className="mt-12 text-center text-gray-500 text-sm">
          <p>Internal AI Assistant Tool © {new Date().getFullYear()}</p>
        </footer>
      </div>
    </div>
  );
};

export default Index;
