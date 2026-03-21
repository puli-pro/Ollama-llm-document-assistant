
import React, { useState, useRef } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { toast } from 'sonner';
import { Upload, File } from 'lucide-react';

interface UploadedFile {
  id: string;
  name: string;
  size: number;
}

interface SelectedFile extends UploadedFile {
  rawFile: File;
}

interface DocumentUploaderProps {
  onUploadComplete: (files: UploadedFile[]) => void;
}

const DocumentUploader: React.FC<DocumentUploaderProps> = ({ onUploadComplete }) => {
  const [files, setFiles] = useState<SelectedFile[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = e.target.files;
    if (!selectedFiles) return;

    const newFiles: SelectedFile[] = [];
    
    Array.from(selectedFiles).forEach(file => {
      // Create a unique ID for each file
      const fileId = `file-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
      
      newFiles.push({
        id: fileId,
        name: file.name,
        size: file.size,
        rawFile: file
      });
    });

    setFiles((prevFiles) => [...prevFiles, ...newFiles]);
    
    // Reset the file input
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleUpload = async () => {
    if (files.length === 0) {
      toast.error('Please select at least one file to upload');
      return;
    }

    setIsUploading(true);
    
    try {
      for (const file of files) {
        const formData = new FormData();
        formData.append('file', file.rawFile);

        const response = await fetch('http://localhost:5000/upload', {
          method: 'POST',
          body: formData,
        });

        const data = await response.json();
        if (!response.ok) {
          throw new Error(data.error || 'Upload failed');
        }
      }

      toast.success(`${files.length} file(s) uploaded successfully`);
      onUploadComplete(files.map(({ id, name, size }) => ({ id, name, size })));
      
    } catch (error) {
      console.error('Upload failed:', error);
      const message = error instanceof Error ? error.message : 'Upload failed. Please try again.';
      toast.error(message);
    } finally {
      setIsUploading(false);
    }
  };

  const removeFile = (id: string) => {
    setFiles(files.filter(file => file.id !== id));
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    
    if (e.dataTransfer.files) {
      const fileList = e.dataTransfer.files;
      const newFiles: SelectedFile[] = [];
      
      Array.from(fileList).forEach(file => {
        const fileId = `file-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
        newFiles.push({
          id: fileId,
          name: file.name,
          size: file.size,
          rawFile: file
        });
      });
      
      setFiles((prevFiles) => [...prevFiles, ...newFiles]);
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return bytes + ' bytes';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  return (
    <Card className="w-full h-full shadow-soft border-t-4 border-t-light-blue-400 backdrop-blur-sm bg-white/90">
      <CardHeader className="pb-3">
        <CardTitle className="text-2xl font-bold text-center text-light-blue-600">Bring Your Model</CardTitle>
      </CardHeader>
      <CardContent>
        <div 
          className="border-2 border-dashed border-light-blue-300 rounded-lg p-8 mb-4 text-center bg-gradient-to-b from-white to-light-blue-50 hover:bg-light-blue-50 transition-colors duration-300"
          onDragOver={handleDragOver}
          onDrop={handleDrop}
        >
          <Upload className="h-12 w-12 mx-auto mb-4 text-light-blue-500 animate-bounce" />
          <p className="mb-2 text-lg font-semibold text-light-blue-700">Drag and drop your PDF files here</p>
          <p className="text-gray-500 mb-4">Or click the button below</p>
          <input
            type="file"
            ref={fileInputRef}
            multiple
            accept=".csv,.xlsx,.xls,.pdf,.docx,.txt"
            onChange={handleFileChange}
            className="hidden"
            id="file-upload"
          />
          <Button 
            onClick={() => fileInputRef.current?.click()}
            className="bg-light-blue-500 hover:bg-light-blue-600 shadow-md hover:shadow-lg"
          >
            Select Files
          </Button>
        </div>

        {files.length > 0 && (
          <div className="mt-6">
            <h3 className="text-lg font-semibold mb-3 text-gray-700">Selected Files</h3>
            <div className="space-y-2 max-h-[250px] overflow-y-auto pr-2 scrollbar-thin scrollbar-thumb-light-blue-200 scrollbar-track-transparent">
              {files.map((file) => (
                <div 
                  key={file.id} 
                  className="flex items-center justify-between p-3 bg-light-blue-50 rounded-md border border-light-blue-100 hover:bg-light-blue-100 transition-colors"
                >
                  <div className="flex items-center">
                    <File className="h-5 w-5 mr-2 text-light-blue-500" />
                    <div>
                      <p className="font-medium truncate max-w-[200px] md:max-w-[300px]">{file.name}</p>
                      <p className="text-sm text-gray-500">{formatFileSize(file.size)}</p>
                    </div>
                  </div>
                  <Button 
                    variant="ghost" 
                    size="sm" 
                    onClick={() => removeFile(file.id)}
                    className="text-gray-500 hover:text-red-500"
                  >
                    Remove
                  </Button>
                </div>
              ))}
            </div>
            
            <Button 
              onClick={handleUpload}
              disabled={isUploading}
              className="w-full mt-4 bg-light-blue-500 hover:bg-light-blue-600 shadow-md hover:shadow-lg transition-all"
            >
              {isUploading ? 
                <span className="flex items-center">
                  <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Uploading...
                </span> 
                : 'Submit Documents'
              }
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default DocumentUploader;
