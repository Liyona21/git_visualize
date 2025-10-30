import { Camera } from 'lucide-react';

interface ScreenshotPlaceholderProps {
  title: string;
  description: string;
  aspectRatio?: '16/9' | '4/3' | '1/1';
}

const ScreenshotPlaceholder = ({ 
  title, 
  description, 
  aspectRatio = '16/9' 
}: ScreenshotPlaceholderProps) => {
  return (
    <div 
      className="bg-gradient-to-br from-purple-100 to-pink-100 rounded-xl border-2 border-dashed border-purple-300 flex items-center justify-center p-8"
      style={{ aspectRatio }}
    >
      <div className="text-center">
        <div className="bg-white w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4 shadow-lg">
          <Camera className="w-8 h-8 text-purple-600" />
        </div>
        <h3 className="text-xl font-bold text-gray-900 mb-2">{title}</h3>
        <p className="text-sm text-gray-600 max-w-xs">{description}</p>
      </div>
    </div>
  );
};

export default ScreenshotPlaceholder;
