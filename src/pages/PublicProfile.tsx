import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAuth } from '@/contexts/AuthContext';
import { 
  ArrowLeft, 
  MapPin, 
  Briefcase, 
  Mail, 
  ExternalLink,
  FileText,
  FolderOpen,
  Users,
  Award,
  Calendar,
  Loader2
} from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Separator } from '@/components/ui/separator';
import { apiGet } from '@/lib/api';
import PostCard, { Post } from '@/components/feed/PostCard';

interface UserProfile {
  id: string;
  name: string;
  email: string;
  domain: string;
  institution?: string;
  profile_pic_url?: string;
  bio?: string;
  location?: string;
  website?: string;
  joined_date?: string;
}

interface UserStats {
  projects: number;
  publications: number;
  collaborators: number;
  posts_count: number;
}

interface Project {
  id: string;
  title: string;
  description: string;
  status: string;
  type?: string;
  visibility?: string;
  created_at?: string;
  updated_at?: string;
  member_count?: number;
  tags?: string[];
  created_by_name?: string;
  user_role?: string;
}

interface Publication {
  id: string;
  title: string;
  description?: string;
  domain?: string;
  keywords?: string[];
  owner_name?: string;
  created_at?: string;
  file_size?: number;
  file_type?: string;
  access_count?: number;
  status?: string;
}

const PublicProfile = () => {
  const { userId } = useParams<{ userId: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [userStats, setUserStats] = useState<UserStats | null>(null);
  const [posts, setPosts] = useState<Post[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [publications, setPublications] = useState<Publication[]>([]);
  const [activeTab, setActiveTab] = useState('posts');

  useEffect(() => {
    if (userId) {
      fetchUserData();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [userId]);

  const fetchUserData = async () => {
    setLoading(true);
    try {
      // Fetch user profile
      const profileRes = await apiGet(`/users/${userId}`);
      if (profileRes.ok) {
        const profileData = await profileRes.json();
        setUserProfile(profileData);
      }

      // Fetch user stats
      const statsRes = await apiGet(`/users/${userId}/stats`);
      if (statsRes.ok) {
        const statsData = await statsRes.json();
        setUserStats(statsData);
      }

      // Fetch user's public posts
      const postsRes = await apiGet(`/posts/user/${userId}`);
      if (postsRes.ok) {
        const postsData = await postsRes.json();
        setPosts(postsData);
      }

      // Fetch user's public projects
      const projectsRes = await apiGet(`/projects/user/${userId}/public`);
      if (projectsRes.ok) {
        const projectsData = await projectsRes.json();
        setProjects(projectsData);
      }

      // Fetch user's publications
      const pubsRes = await apiGet(`/publications/user/${userId}`);
      if (pubsRes.ok) {
        const pubsData = await pubsRes.json();
        setPublications(pubsData);
      }
    } catch (error) {
      console.error('Error fetching user data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getInitials = (name: string) => {
    return name
      .split(' ')
      .map(n => n[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  const handlePostUpdate = () => {
    // Refresh posts when updated
    fetchUserData();
  };

  const handlePostDelete = () => {
    // Refresh posts when deleted
    fetchUserData();
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long'
    });
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  if (!userProfile) {
    return (
      <div className="flex flex-col items-center justify-center h-screen">
        <h2 className="text-2xl font-bold mb-4">User not found</h2>
        <Button onClick={() => navigate('/feed')}>Back to Feed</Button>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <div className="border-b bg-card/50 backdrop-blur-sm sticky top-0 z-10">
        <div className="container mx-auto px-4 py-4">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => navigate(-1)}
            className="mb-2"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back
          </Button>
        </div>
      </div>

      <div className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Profile Header Card */}
        <Card className="mb-6">
          <CardContent className="p-6">
            <div className="flex flex-col md:flex-row gap-6">
              {/* Avatar */}
              <Avatar className="w-32 h-32">
                <AvatarImage src={userProfile.profile_pic_url} alt={userProfile.name} />
                <AvatarFallback className="text-3xl">
                  {getInitials(userProfile.name)}
                </AvatarFallback>
              </Avatar>

              {/* User Info */}
              <div className="flex-1">
                <h1 className="text-3xl font-bold mb-2">{userProfile.name}</h1>
                
                <div className="flex flex-wrap gap-4 text-muted-foreground mb-4">
                  {userProfile.domain && (
                    <div className="flex items-center gap-2">
                      <Briefcase className="w-4 h-4" />
                      <span>{userProfile.domain}</span>
                    </div>
                  )}
                  {userProfile.institution && (
                    <div className="flex items-center gap-2">
                      <Award className="w-4 h-4" />
                      <span>{userProfile.institution}</span>
                    </div>
                  )}
                  {userProfile.location && (
                    <div className="flex items-center gap-2">
                      <MapPin className="w-4 h-4" />
                      <span>{userProfile.location}</span>
                    </div>
                  )}
                  {userProfile.joined_date && (
                    <div className="flex items-center gap-2">
                      <Calendar className="w-4 h-4" />
                      <span>Joined {formatDate(userProfile.joined_date)}</span>
                    </div>
                  )}
                </div>

                {userProfile.bio && (
                  <p className="text-muted-foreground mb-4">{userProfile.bio}</p>
                )}

                <div className="flex flex-wrap gap-2 mb-4">
                  {userProfile.website && (
                    <Button variant="outline" size="sm" asChild>
                      <a href={userProfile.website} target="_blank" rel="noopener noreferrer">
                        <ExternalLink className="w-4 h-4 mr-2" />
                        Website
                      </a>
                    </Button>
                  )}
                  <Button variant="outline" size="sm">
                    <Mail className="w-4 h-4 mr-2" />
                    Contact
                  </Button>
                </div>

                {/* Stats */}
                {userStats && (
                  <div className="flex flex-wrap gap-6 pt-4 border-t">
                    <div>
                      <div className="text-2xl font-bold">{userStats.projects}</div>
                      <div className="text-sm text-muted-foreground">Projects</div>
                    </div>
                    <div>
                      <div className="text-2xl font-bold">{userStats.publications}</div>
                      <div className="text-sm text-muted-foreground">Publications</div>
                    </div>
                    <div>
                      <div className="text-2xl font-bold">{userStats.collaborators}</div>
                      <div className="text-sm text-muted-foreground">Collaborators</div>
                    </div>
                    <div>
                      <div className="text-2xl font-bold">{userStats.posts_count}</div>
                      <div className="text-sm text-muted-foreground">Posts</div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Tabs for different sections */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="posts">Posts</TabsTrigger>
            <TabsTrigger value="projects">Projects</TabsTrigger>
            <TabsTrigger value="publications">Publications</TabsTrigger>
          </TabsList>

          {/* Posts Tab */}
          <TabsContent value="posts" className="mt-6">
            <div className="space-y-4">
              {posts.length === 0 ? (
                <Card>
                  <CardContent className="flex flex-col items-center justify-center py-12">
                    <FileText className="w-12 h-12 text-muted-foreground mb-4" />
                    <p className="text-muted-foreground">No posts yet</p>
                  </CardContent>
                </Card>
              ) : (
                posts.map((post) => (
                  <PostCard 
                    key={post.id} 
                    post={post}
                    currentUserId={user?.id || ''}
                    onUpdate={handlePostUpdate}
                    onDelete={handlePostDelete}
                  />
                ))
              )}
            </div>
          </TabsContent>

          {/* Projects Tab */}
          <TabsContent value="projects" className="mt-6">
            <div className="grid gap-4">
              {projects.length === 0 ? (
                <Card>
                  <CardContent className="flex flex-col items-center justify-center py-12">
                    <FolderOpen className="w-12 h-12 text-muted-foreground mb-4" />
                    <p className="text-muted-foreground">No public projects</p>
                  </CardContent>
                </Card>
              ) : (
                projects.map((project) => (
                  <Card key={project.id} className="hover:shadow-lg transition-shadow">
                    <CardHeader>
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <CardTitle className="text-xl">{project.title}</CardTitle>
                          <CardDescription className="mt-2">
                            {project.description}
                          </CardDescription>
                        </div>
                        <Badge variant={project.status === 'active' ? 'default' : 'secondary'}>
                          {project.status}
                        </Badge>
                      </div>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-center gap-4 text-sm text-muted-foreground">
                        <div className="flex items-center gap-2">
                          <Users className="w-4 h-4" />
                          <span>{project.member_count || 1} members</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <Calendar className="w-4 h-4" />
                          <span>{formatDate(project.created_at)}</span>
                        </div>
                      </div>
                      <Button 
                        variant="outline" 
                        size="sm" 
                        className="mt-4"
                        onClick={() => navigate(`/projects/${project.id}`)}
                      >
                        View Project
                      </Button>
                    </CardContent>
                  </Card>
                ))
              )}
            </div>
          </TabsContent>

          {/* Publications Tab */}
          <TabsContent value="publications" className="mt-6">
            <div className="space-y-4">
              {publications.length === 0 ? (
                <Card>
                  <CardContent className="flex flex-col items-center justify-center py-12">
                    <FileText className="w-12 h-12 text-muted-foreground mb-4" />
                    <p className="text-muted-foreground">No publications yet</p>
                  </CardContent>
                </Card>
              ) : (
                publications.map((pub) => (
                  <Card key={pub.id}>
                    <CardHeader>
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <CardTitle className="text-lg">{pub.title}</CardTitle>
                          <CardDescription className="mt-2">
                            {pub.domain && <Badge variant="secondary" className="mr-2">{pub.domain}</Badge>}
                            {pub.created_at && formatDate(pub.created_at)}
                          </CardDescription>
                        </div>
                        <Badge variant={pub.status === 'published' ? 'default' : 'secondary'}>
                          {pub.status}
                        </Badge>
                      </div>
                    </CardHeader>
                    <CardContent>
                      {pub.description && (
                        <p className="text-sm text-muted-foreground line-clamp-3 mb-4">
                          {pub.description}
                        </p>
                      )}
                      <div className="flex flex-wrap gap-2 mb-4">
                        {pub.keywords?.map((keyword, i) => (
                          <Badge key={i} variant="outline">{keyword}</Badge>
                        ))}
                      </div>
                      <div className="flex items-center gap-4 text-sm text-muted-foreground">
                        <div className="flex items-center gap-2">
                          <FileText className="w-4 h-4" />
                          <span>{pub.file_type?.split('/')[1] || 'document'}</span>
                        </div>
                        {pub.access_count !== undefined && (
                          <div className="flex items-center gap-2">
                            <Users className="w-4 h-4" />
                            <span>{pub.access_count} access{pub.access_count !== 1 ? 'es' : ''}</span>
                          </div>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                ))
              )}
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default PublicProfile;
