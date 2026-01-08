import React from 'react';
import { Shield, ExternalLink, CheckCircle, Loader2, Hash, Clock } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import { Card, CardContent } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';

interface BlockchainProof {
  success: boolean;
  tx_hash?: string;
  block_number?: number;
  content_hash?: string;
  timestamp?: string;
  verified?: boolean;
  mode?: string;
  network?: string;
  explorer_url?: string | null;
}

interface BlockchainBadgeProps {
  blockchainProof?: BlockchainProof;
  compact?: boolean;
  className?: string;
}

export const BlockchainBadge: React.FC<BlockchainBadgeProps> = ({
  blockchainProof,
  compact = false,
  className = ''
}) => {
  if (!blockchainProof?.success || !blockchainProof?.verified) {
    return null;
  }

  const isSimulation = blockchainProof.mode === 'simulation';
  const networkName = isSimulation ? 'Simulation Mode' : blockchainProof.network || 'Polygon Mumbai';

  const formatHash = (hash: string) => {
    if (!hash) return 'N/A';
    return `${hash.substring(0, 10)}...${hash.substring(hash.length - 8)}`;
  };

  const formatDate = (dateString?: string) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (compact) {
    return (
      <Dialog>
        <DialogTrigger asChild>
          <Badge 
            variant="outline" 
            className={`gap-1.5 cursor-pointer hover:bg-accent transition-colors border-green-500/50 bg-green-500/5 ${className}`}
          >
            <Shield className="w-3 h-3 text-green-600" />
            <span className="text-green-600 font-medium">Blockchain Verified</span>
          </Badge>
        </DialogTrigger>
        <DialogContent className="max-w-md">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <Shield className="w-5 h-5 text-green-600" />
              Blockchain Verification
            </DialogTitle>
            <DialogDescription>
              This publication is timestamped on the blockchain
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-4">
            <Card>
              <CardContent className="pt-6 space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">Status</span>
                  <Badge variant="outline" className="gap-1 border-green-500/50 bg-green-500/10">
                    <CheckCircle className="w-3 h-3 text-green-600" />
                    <span className="text-green-600">Verified</span>
                  </Badge>
                </div>

                <Separator />

                <div>
                  <span className="text-sm text-muted-foreground block mb-1">Network</span>
                  <span className="text-sm font-medium">{networkName}</span>
                </div>

                {blockchainProof.tx_hash && (
                  <>
                    <div>
                      <span className="text-sm text-muted-foreground block mb-1">Transaction Hash</span>
                      <code className="text-xs font-mono bg-accent/50 px-2 py-1 rounded block break-all">
                        {blockchainProof.tx_hash}
                      </code>
                    </div>
                  </>
                )}

                {blockchainProof.block_number && (
                  <div>
                    <span className="text-sm text-muted-foreground block mb-1">Block Number</span>
                    <span className="text-sm font-medium">{blockchainProof.block_number.toLocaleString()}</span>
                  </div>
                )}

                {blockchainProof.timestamp && (
                  <div>
                    <span className="text-sm text-muted-foreground block mb-1">Timestamp</span>
                    <span className="text-sm font-medium">{formatDate(blockchainProof.timestamp)}</span>
                  </div>
                )}

                {blockchainProof.content_hash && (
                  <div>
                    <span className="text-sm text-muted-foreground block mb-1">Content Hash (SHA-256)</span>
                    <code className="text-xs font-mono bg-accent/50 px-2 py-1 rounded block break-all">
                      {blockchainProof.content_hash}
                    </code>
                  </div>
                )}
              </CardContent>
            </Card>

            {blockchainProof.explorer_url && !isSimulation && (
              <Button 
                variant="outline" 
                className="w-full gap-2"
                onClick={() => window.open(blockchainProof.explorer_url!, '_blank')}
              >
                <ExternalLink className="w-4 h-4" />
                View on Blockchain Explorer
              </Button>
            )}

            {isSimulation && (
              <div className="flex items-start gap-2 p-3 rounded-lg bg-amber-500/10 border border-amber-500/20">
                <Clock className="w-4 h-4 text-amber-600 mt-0.5 flex-shrink-0" />
                <p className="text-xs text-amber-800 dark:text-amber-200">
                  This is a simulated blockchain timestamp for demonstration purposes. 
                  In production, this would be a real transaction on Polygon blockchain.
                </p>
              </div>
            )}
          </div>
        </DialogContent>
      </Dialog>
    );
  }

  // Full card view for detailed display
  return (
    <Card className={`border-green-500/30 bg-gradient-to-br from-green-500/5 to-transparent ${className}`}>
      <CardContent className="pt-6">
        <div className="flex items-start gap-4">
          <div className="flex-shrink-0">
            <div className="w-12 h-12 rounded-full bg-green-500/10 flex items-center justify-center">
              <Shield className="w-6 h-6 text-green-600" />
            </div>
          </div>
          
          <div className="flex-1 space-y-3">
            <div>
              <h3 className="font-semibold text-lg flex items-center gap-2">
                Blockchain Verified
                <CheckCircle className="w-5 h-5 text-green-600" />
              </h3>
              <p className="text-sm text-muted-foreground">
                This publication has been timestamped on the blockchain, providing immutable proof of authenticity.
              </p>
            </div>

            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span className="text-muted-foreground block mb-1">Network</span>
                <span className="font-medium">{networkName}</span>
              </div>
              
              {blockchainProof.block_number && (
                <div>
                  <span className="text-muted-foreground block mb-1">Block Number</span>
                  <span className="font-medium">{blockchainProof.block_number.toLocaleString()}</span>
                </div>
              )}
              
              {blockchainProof.timestamp && (
                <div className="col-span-2">
                  <span className="text-muted-foreground block mb-1">Timestamp</span>
                  <span className="font-medium">{formatDate(blockchainProof.timestamp)}</span>
                </div>
              )}
            </div>

            {blockchainProof.tx_hash && (
              <div>
                <span className="text-sm text-muted-foreground block mb-1">Transaction Hash</span>
                <code className="text-xs font-mono bg-accent/50 px-3 py-2 rounded block break-all">
                  {blockchainProof.tx_hash}
                </code>
              </div>
            )}

            {blockchainProof.content_hash && (
              <div>
                <span className="text-sm text-muted-foreground block mb-1">Content Hash (SHA-256)</span>
                <code className="text-xs font-mono bg-accent/50 px-3 py-2 rounded block break-all">
                  {blockchainProof.content_hash}
                </code>
              </div>
            )}

            <div className="flex gap-2 pt-2">
              {blockchainProof.explorer_url && !isSimulation && (
                <Button 
                  size="sm"
                  variant="outline" 
                  className="gap-2"
                  onClick={() => window.open(blockchainProof.explorer_url!, '_blank')}
                >
                  <ExternalLink className="w-3 h-3" />
                  View on Explorer
                </Button>
              )}
              
              <Badge variant="secondary" className="gap-1">
                <Hash className="w-3 h-3" />
                Tamper-Proof
              </Badge>
            </div>

            {isSimulation && (
              <div className="flex items-start gap-2 p-3 rounded-lg bg-amber-500/10 border border-amber-500/20">
                <Clock className="w-4 h-4 text-amber-600 mt-0.5 flex-shrink-0" />
                <p className="text-xs text-amber-800 dark:text-amber-200">
                  <strong>Demo Mode:</strong> This is a simulated blockchain timestamp for demonstration. 
                  In production, this would be a real transaction on Polygon blockchain with actual gas fees.
                </p>
              </div>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default BlockchainBadge;
