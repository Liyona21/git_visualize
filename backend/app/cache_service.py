"""
Cache Service - MongoDB-based caching with FIFO eviction
Stores dashboard, commits, PRs, and analytics data separately
Implements 10-record limit per collection with automatic cleanup
"""

import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from app.database import db

logger = logging.getLogger(__name__)


class CacheService:
    """
    Service for caching GitHub data in MongoDB
    - Separate collections for each data type
    - FIFO eviction policy (max 10 records per user per collection)
    - Automatic cleanup of old records
    """
    
    def __init__(self):
        self.max_records_per_user = 10  # FIFO limit
        
        # Collection names
        self.DASHBOARD_COLLECTION = "cache_dashboard"
        self.COMMITS_COLLECTION = "cache_commits"
        self.PRS_COLLECTION = "cache_pull_requests"
        self.ANALYTICS_COLLECTION = "cache_analytics"
    
    async def connect(self):
        """Initialize cache service - creates indexes"""
        try:
            logger.info("Initializing Cache Service...")
            # Create indexes for efficient queries
            await self._create_indexes()
            logger.info("✅ Cache Service initialized")
        except Exception as e:
            logger.error(f"❌ Error initializing cache service: {e}")
    
    async def disconnect(self):
        """Disconnect - no-op since we use shared db connection"""
        logger.info("👋 Cache Service shutdown")
    
    async def _create_indexes(self):
        """Create indexes for all cache collections"""
        collections = [
            self.DASHBOARD_COLLECTION,
            self.COMMITS_COLLECTION,
            self.PRS_COLLECTION,
            self.ANALYTICS_COLLECTION
        ]
        
        for collection_name in collections:
            collection = db.db[collection_name]
            
            # Index on username and created_at for efficient FIFO queries
            await collection.create_index([
                ("username", 1),
                ("created_at", -1)  # Descending for newest first
            ])
            
            # TTL index - auto-delete records older than 7 days
            await collection.create_index(
                "created_at",
                expireAfterSeconds=604800  # 7 days
            )
            
        logger.info("✅ Cache indexes created")
    
    async def _enforce_fifo_limit(self, collection_name: str, username: str):
        """
        Enforce FIFO limit: Keep only the latest 10 records per user
        Delete oldest records if limit exceeded
        """
        collection = db.db[collection_name]
        
        # Count records for this user
        count = await collection.count_documents({"username": username})
        
        # If exceeded limit, delete oldest records
        if count >= self.max_records_per_user:
            # Find oldest records to delete
            records_to_delete = count - self.max_records_per_user + 1  # +1 for new record
            
            oldest_records = await collection.find(
                {"username": username}
            ).sort("created_at", 1).limit(records_to_delete).to_list(length=records_to_delete)
            
            # Delete by _id
            if oldest_records:
                ids_to_delete = [record["_id"] for record in oldest_records]
                result = await collection.delete_many({"_id": {"$in": ids_to_delete}})
                logger.info(f"🗑️ Deleted {result.deleted_count} old records from {collection_name} for user {username}")
    
    # ============================================
    # DASHBOARD CACHE
    # ============================================
    
    async def save_dashboard_data(self, username: str, data: Dict[str, Any]):
        """
        Save dashboard data to cache
        Automatically enforces FIFO limit
        """
        try:
            # Enforce FIFO limit before inserting
            await self._enforce_fifo_limit(self.DASHBOARD_COLLECTION, username)
            
            # Convert Pydantic model to dict if needed
            if hasattr(data, 'model_dump'):  # Pydantic v2
                serialized_data = data.model_dump()
            elif hasattr(data, 'dict'):  # Pydantic v1
                serialized_data = data.dict()
            elif isinstance(data, dict):
                serialized_data = data
            else:
                serialized_data = str(data)
            
            # Prepare cache document
            cache_doc = {
                "username": username,
                "data": serialized_data,
                "created_at": datetime.now(timezone.utc),
                "cache_type": "dashboard"
            }
            
            # Insert into MongoDB
            collection = db.db[self.DASHBOARD_COLLECTION]
            result = await collection.insert_one(cache_doc)
            
            logger.info(f"💾 Dashboard data cached for {username} (id: {result.inserted_id})")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error caching dashboard data: {e}", exc_info=True)
            return False
    
    async def get_dashboard_data(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Get latest dashboard data from cache
        Returns None if not found or expired
        """
        try:
            collection = db.db[self.DASHBOARD_COLLECTION]
            
            # Find latest record for user
            cache_doc = await collection.find_one(
                {"username": username},
                sort=[("created_at", -1)]  # Latest first
            )
            
            if cache_doc:
                logger.info(f"✅ Dashboard data retrieved from cache for {username}")
                return cache_doc["data"]
            else:
                logger.info(f"⚠️ No cached dashboard data for {username}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error retrieving dashboard data: {e}", exc_info=True)
            return None
    
    async def get_dashboard_history(self, username: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get dashboard data history (last N records)"""
        try:
            collection = db.db[self.DASHBOARD_COLLECTION]
            
            cursor = collection.find(
                {"username": username}
            ).sort("created_at", -1).limit(limit)
            
            history = await cursor.to_list(length=limit)
            
            # Format response
            return [
                {
                    "created_at": doc["created_at"],
                    "data": doc["data"]
                }
                for doc in history
            ]
            
        except Exception as e:
            logger.error(f"❌ Error retrieving dashboard history: {e}", exc_info=True)
            return []
    
    # ============================================
    # COMMITS CACHE
    # ============================================
    
    async def save_commits_data(self, username: str, data: List[Dict[str, Any]]):
        """Save commits data to cache with FIFO limit"""
        try:
            await self._enforce_fifo_limit(self.COMMITS_COLLECTION, username)
            
            # Convert Pydantic models to dicts if needed
            serialized_data = []
            for item in data:
                if hasattr(item, 'model_dump'):  # Pydantic v2
                    serialized_data.append(item.model_dump())
                elif hasattr(item, 'dict'):  # Pydantic v1
                    serialized_data.append(item.dict())
                elif isinstance(item, dict):
                    serialized_data.append(item)
                else:
                    serialized_data.append(str(item))
            
            cache_doc = {
                "username": username,
                "data": serialized_data,
                "created_at": datetime.now(timezone.utc),
                "cache_type": "commits",
                "count": len(serialized_data)
            }
            
            collection = db.db[self.COMMITS_COLLECTION]
            result = await collection.insert_one(cache_doc)
            
            logger.info(f"💾 Commits data cached for {username} ({len(data)} commits)")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error caching commits data: {e}", exc_info=True)
            return False
    
    async def get_commits_data(self, username: str) -> Optional[List[Dict[str, Any]]]:
        """Get latest commits data from cache"""
        try:
            collection = db.db[self.COMMITS_COLLECTION]
            
            cache_doc = await collection.find_one(
                {"username": username},
                sort=[("created_at", -1)]
            )
            
            if cache_doc:
                logger.info(f"✅ Commits data retrieved from cache for {username}")
                return cache_doc["data"]
            else:
                logger.info(f"⚠️ No cached commits data for {username}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error retrieving commits data: {e}", exc_info=True)
            return None
    
    # ============================================
    # PULL REQUESTS CACHE
    # ============================================
    
    async def save_prs_data(self, username: str, data: List[Dict[str, Any]]):
        """Save pull requests data to cache with FIFO limit"""
        try:
            await self._enforce_fifo_limit(self.PRS_COLLECTION, username)
            
            # Convert Pydantic models to dicts if needed
            serialized_data = []
            for item in data:
                if hasattr(item, 'model_dump'):  # Pydantic v2
                    serialized_data.append(item.model_dump())
                elif hasattr(item, 'dict'):  # Pydantic v1
                    serialized_data.append(item.dict())
                elif isinstance(item, dict):
                    serialized_data.append(item)
                else:
                    serialized_data.append(str(item))
            
            cache_doc = {
                "username": username,
                "data": serialized_data,
                "created_at": datetime.now(timezone.utc),
                "cache_type": "pull_requests",
                "count": len(serialized_data)
            }
            
            collection = db.db[self.PRS_COLLECTION]
            result = await collection.insert_one(cache_doc)
            
            logger.info(f"💾 PRs data cached for {username} ({len(data)} PRs)")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error caching PRs data: {e}", exc_info=True)
            return False
    
    async def get_prs_data(self, username: str) -> Optional[List[Dict[str, Any]]]:
        """Get latest pull requests data from cache"""
        try:
            collection = db.db[self.PRS_COLLECTION]
            
            cache_doc = await collection.find_one(
                {"username": username},
                sort=[("created_at", -1)]
            )
            
            if cache_doc:
                logger.info(f"✅ PRs data retrieved from cache for {username}")
                return cache_doc["data"]
            else:
                logger.info(f"⚠️ No cached PRs data for {username}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error retrieving PRs data: {e}", exc_info=True)
            return None
    
    # ============================================
    # ANALYTICS CACHE
    # ============================================
    
    async def save_analytics_data(self, username: str, data: Dict[str, Any], days: int = 90):
        """Save analytics data to cache with FIFO limit"""
        try:
            await self._enforce_fifo_limit(self.ANALYTICS_COLLECTION, username)
            
            # Convert Pydantic model to dict if needed
            if hasattr(data, 'model_dump'):  # Pydantic v2
                serialized_data = data.model_dump()
            elif hasattr(data, 'dict'):  # Pydantic v1
                serialized_data = data.dict()
            elif isinstance(data, dict):
                serialized_data = data
            else:
                serialized_data = str(data)
            
            cache_doc = {
                "username": username,
                "data": serialized_data,
                "days": days,
                "created_at": datetime.now(timezone.utc),
                "cache_type": "analytics"
            }
            
            collection = db.db[self.ANALYTICS_COLLECTION]
            result = await collection.insert_one(cache_doc)
            
            logger.info(f"💾 Analytics data cached for {username} ({days} days)")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error caching analytics data: {e}", exc_info=True)
            return False
    
    async def get_analytics_data(self, username: str, days: int = 90) -> Optional[Dict[str, Any]]:
        """Get latest analytics data from cache"""
        try:
            collection = db.db[self.ANALYTICS_COLLECTION]
            
            # Find matching username and days parameter
            cache_doc = await collection.find_one(
                {"username": username, "days": days},
                sort=[("created_at", -1)]
            )
            
            if cache_doc:
                logger.info(f"✅ Analytics data retrieved from cache for {username}")
                return cache_doc["data"]
            else:
                logger.info(f"⚠️ No cached analytics data for {username} ({days} days)")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error retrieving analytics data: {e}", exc_info=True)
            return None
    
    # ============================================
    # UTILITY METHODS
    # ============================================
    
    async def clear_user_cache(self, username: str):
        """Clear all cached data for a user"""
        try:
            collections = [
                self.DASHBOARD_COLLECTION,
                self.COMMITS_COLLECTION,
                self.PRS_COLLECTION,
                self.ANALYTICS_COLLECTION
            ]
            
            total_deleted = 0
            for collection_name in collections:
                collection = db.db[collection_name]
                result = await collection.delete_many({"username": username})
                total_deleted += result.deleted_count
            
            logger.info(f"🗑️ Cleared {total_deleted} cached records for {username}")
            return total_deleted
            
        except Exception as e:
            logger.error(f"❌ Error clearing user cache: {e}", exc_info=True)
            return 0
    
    async def get_cache_stats(self, username: str) -> Dict[str, int]:
        """Get cache statistics for a user"""
        try:
            stats = {}
            
            collections = {
                "dashboard": self.DASHBOARD_COLLECTION,
                "commits": self.COMMITS_COLLECTION,
                "pull_requests": self.PRS_COLLECTION,
                "analytics": self.ANALYTICS_COLLECTION
            }
            
            for cache_type, collection_name in collections.items():
                collection = db.db[collection_name]
                count = await collection.count_documents({"username": username})
                stats[cache_type] = count
            
            stats["total"] = sum(stats.values())
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ Error getting cache stats: {e}", exc_info=True)
            return {}
    
    async def cleanup_old_records(self):
        """
        Manual cleanup of old records (beyond TTL)
        Called by scheduled job
        """
        try:
            collections = [
                self.DASHBOARD_COLLECTION,
                self.COMMITS_COLLECTION,
                self.PRS_COLLECTION,
                self.ANALYTICS_COLLECTION
            ]
            
            total_deleted = 0
            cutoff_date = datetime.now(timezone.utc)
            
            for collection_name in collections:
                collection = db.db[collection_name]
                
                # Delete records older than 7 days
                result = await collection.delete_many({
                    "created_at": {"$lt": cutoff_date}
                })
                total_deleted += result.deleted_count
            
            logger.info(f"🧹 Cleanup: Deleted {total_deleted} old cache records")
            return total_deleted
            
        except Exception as e:
            logger.error(f"❌ Error during cleanup: {e}", exc_info=True)
            return 0


# Global cache service instance
cache_service = CacheService()
