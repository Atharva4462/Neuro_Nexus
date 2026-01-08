import React, { useState, useEffect } from 'react';
import { Shield, CheckCircle, AlertCircle, Loader2, Server, Hash, Clock, ExternalLink } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import { Separator } from '@/components/ui/separator';
import { apiGet } from '@/lib/api';

interface BlockchainStatus {
  mode: string;
  timestamp: string;
  connected?: boolean;
  network?: string;
  chain_id?: number;
  latest_block?: number;
  account?: string;
  rpc_url?: string;
  note?: string;
}

export const BlockchainStatus: React.FC = () => {
  const [status, setStatus] = useState<BlockchainStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchBlockchainStatus();
  }, []);

  const fetchBlockchainStatus = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiGet('/publications/blockchain/status');
      if (response.ok) {
        const data = await response.json();
        setStatus(data);
      } else {
        throw new Error('Failed to fetch blockchain status');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  };

  const getModeInfo = () => {
    if (!status) return null;

    switch (status.mode) {
      case 'blockchain':
        return {
          color: 'text-green-600',
          bgColor: 'bg-green-500/10',
          borderColor: 'border-green-500/50',
          icon: <Shield className="w-5 h-5 text-green-600" />,
          title: 'Blockchain Connected',
          description: 'Real blockchain transactions enabled'
        };
      case 'simulation':
        return {
          color: 'text-amber-600',
          bgColor: 'bg-amber-500/10',
          borderColor: 'border-amber-500/50',
          icon: <Clock className="w-5 h-5 text-amber-600" />,
          title: 'Simulation Mode',
          description: 'Demo mode for testing and presentations'
        };
      default:
        return {
          color: 'text-red-600',
          bgColor: 'bg-red-500/10',
          borderColor: 'border-red-500/50',
          icon: <AlertCircle className="w-5 h-5 text-red-600" />,
          title: 'Error',
          description: 'Blockchain service unavailable'
        };
    }
  };

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Shield className="w-5 h-5" />
            Blockchain Status
          </CardTitle>
          <CardDescription>
            Real-time blockchain integration status
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center py-8">
            <Loader2 className="w-8 h-8 animate-spin text-muted-foreground" />
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Shield className="w-5 h-5" />
            Blockchain Status
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Alert variant="destructive">
            <AlertCircle className="h-4 w-4" />
            <AlertTitle>Error</AlertTitle>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
          <Button 
            variant="outline" 
            onClick={fetchBlockchainStatus}
            className="mt-4"
          >
            Retry
          </Button>
        </CardContent>
      </Card>
    );
  }

  const modeInfo = getModeInfo();

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Shield className="w-5 h-5" />
          Blockchain Status
        </CardTitle>
        <CardDescription>
          Real-time blockchain integration status
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Status Badge */}
        {modeInfo && (
          <div className={`p-4 rounded-lg border ${modeInfo.borderColor} ${modeInfo.bgColor}`}>
            <div className="flex items-center gap-3">
              {modeInfo.icon}
              <div className="flex-1">
                <h3 className={`font-semibold ${modeInfo.color}`}>
                  {modeInfo.title}
                </h3>
                <p className="text-sm text-muted-foreground">
                  {modeInfo.description}
                </p>
              </div>
              {status?.mode === 'blockchain' && status.connected && (
                <Badge variant="outline" className="gap-1 border-green-500/50 bg-green-500/10">
                  <CheckCircle className="w-3 h-3 text-green-600" />
                  <span className="text-green-600">Online</span>
                </Badge>
              )}
            </div>
          </div>
        )}

        {/* Network Information */}
        {status && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <span className="text-sm text-muted-foreground block mb-1">Network</span>
                <div className="flex items-center gap-2">
                  <Server className="w-4 h-4 text-muted-foreground" />
                  <span className="font-medium text-sm">
                    {status.network || 'Unknown'}
                  </span>
                </div>
              </div>

              <div>
                <span className="text-sm text-muted-foreground block mb-1">Mode</span>
                <Badge variant="secondary" className="text-xs">
                  {status.mode}
                </Badge>
              </div>

              {status.chain_id && (
                <div>
                  <span className="text-sm text-muted-foreground block mb-1">Chain ID</span>
                  <span className="font-medium text-sm">{status.chain_id}</span>
                </div>
              )}

              {status.latest_block && (
                <div>
                  <span className="text-sm text-muted-foreground block mb-1">Latest Block</span>
                  <span className="font-medium text-sm">
                    {status.latest_block.toLocaleString()}
                  </span>
                </div>
              )}
            </div>

            <Separator />

            {status.account && (
              <div>
                <span className="text-sm text-muted-foreground block mb-1">Account Address</span>
                <code className="text-xs font-mono bg-accent/50 px-3 py-2 rounded block break-all">
                  {status.account}
                </code>
              </div>
            )}

            {status.rpc_url && (
              <div>
                <span className="text-sm text-muted-foreground block mb-1">RPC URL</span>
                <code className="text-xs font-mono bg-accent/50 px-3 py-2 rounded block break-all">
                  {status.rpc_url}
                </code>
              </div>
            )}

            <div>
              <span className="text-sm text-muted-foreground block mb-1">Last Updated</span>
              <span className="text-sm font-medium">{formatDate(status.timestamp)}</span>
            </div>
          </div>
        )}

        {/* Simulation Mode Notice */}
        {status?.mode === 'simulation' && status.note && (
          <Alert>
            <Clock className="h-4 w-4" />
            <AlertTitle>Demo Mode Active</AlertTitle>
            <AlertDescription className="text-xs">
              {status.note}
            </AlertDescription>
          </Alert>
        )}

        {/* Action Buttons */}
        <div className="flex gap-2">
          <Button 
            variant="outline" 
            size="sm"
            onClick={fetchBlockchainStatus}
            className="gap-2"
          >
            <Server className="w-4 h-4" />
            Refresh Status
          </Button>
          
          {status?.mode === 'blockchain' && (
            <Button 
              variant="outline" 
              size="sm"
              className="gap-2"
              onClick={() => window.open('https://mumbai.polygonscan.com/', '_blank')}
            >
              <ExternalLink className="w-4 h-4" />
              View Explorer
            </Button>
          )}
        </div>

        {/* Feature List */}
        <div className="pt-4 border-t">
          <h4 className="font-semibold text-sm mb-3">Features Enabled</h4>
          <div className="space-y-2">
            <div className="flex items-center gap-2 text-sm">
              <CheckCircle className="w-4 h-4 text-green-600" />
              <span>Immutable publication timestamping</span>
            </div>
            <div className="flex items-center gap-2 text-sm">
              <CheckCircle className="w-4 h-4 text-green-600" />
              <span>Content hash verification (SHA-256)</span>
            </div>
            <div className="flex items-center gap-2 text-sm">
              <CheckCircle className="w-4 h-4 text-green-600" />
              <span>Transaction verification</span>
            </div>
            <div className="flex items-center gap-2 text-sm">
              <CheckCircle className="w-4 h-4 text-green-600" />
              <span>Automatic fallback protection</span>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default BlockchainStatus;
